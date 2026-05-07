"""Technical question generation based on the candidate's tech stack."""

from __future__ import annotations

import json
import re
from collections.abc import Iterable

from .constants import QUESTION_COUNT_MAX, QUESTION_COUNT_MIN
from .extractors import extract_years, normalize_tech_stack

TECH_ALIASES = {
    "c": {"c"},
    "cpp": {"c++", "cpp"},
    "csharp": {"c#", "csharp", ".net", "dotnet"},
    "python": {"python", "py"},
    "django": {"django"},
    "fastapi": {"fastapi", "fast api"},
    "javascript": {"javascript", "js", "ecmascript"},
    "typescript": {"typescript", "ts"},
    "react": {"react", "reactjs", "react.js"},
    "node": {"node", "nodejs", "node.js", "express"},
    "java": {"java"},
    "spring": {"spring", "spring boot"},
    "sql": {"sql", "mysql", "postgres", "postgresql", "sqlite", "oracle"},
    "mongodb": {"mongodb", "mongo"},
    "aws": {"aws", "amazon web services"},
    "azure": {"azure"},
    "gcp": {"gcp", "google cloud"},
    "docker": {"docker"},
    "kubernetes": {"kubernetes", "k8s"},
    "devops": {"devops", "ci/cd", "cicd", "jenkins", "github actions", "gitlab ci"},
    "machine learning": {"machine learning", "ml", "scikit", "tensorflow", "pytorch"},
    "llms": {"llm", "llms", "rag", "langchain", "genai", "generative ai", "openai"},
    "php": {"php"},
    "laravel": {"laravel"},
    "ruby": {"ruby"},
    "rails": {"rails", "ruby on rails"},
    "go": {"go", "golang"},
    "rust": {"rust"},
}

DISPLAY_NAMES = {
    "node": "Node.js",
    "sql": "SQL",
    "aws": "AWS",
    "azure": "Azure",
    "gcp": "GCP",
    "llms": "LLMs",
    "cpp": "C++",
    "csharp": "C#/.NET",
    "php": "PHP",
    "laravel": "Laravel",
    "ruby": "Ruby",
    "rails": "Ruby on Rails",
    "go": "Go",
    "rust": "Rust",
}

QUESTION_TEMPLATES = {
    "c": {
        "foundational": "In C, how do pointers and memory allocation affect how you design safe functions?",
        "intermediate": "How would you debug memory corruption or undefined behavior in a C program?",
        "advanced": "How would you design a C system where performance, memory safety, and portability all matter?",
    },
    "cpp": {
        "foundational": "In C++, how do constructors, destructors, and RAII help manage resources safely?",
        "intermediate": "How would you decide between value semantics, smart pointers, and references in C++ code?",
        "advanced": "How would you design a C++ service or library where latency, ownership, and ABI compatibility are important?",
    },
    "csharp": {
        "foundational": "In C#/.NET, how do classes, interfaces, and dependency injection help structure an application?",
        "intermediate": "How would you design error handling, async calls, and data access in a .NET API?",
        "advanced": "How would you diagnose performance issues in a .NET service with high traffic and database pressure?",
    },
    "python": {
        "foundational": "In Python, how would you choose between a list, tuple, set, and dictionary for a real feature?",
        "intermediate": "Describe how you have used decorators, generators, or context managers to make Python code cleaner or safer.",
        "advanced": "How would you design a high-throughput Python service while keeping concurrency, observability, and testability under control?",
    },
    "django": {
        "foundational": "In Django, what is the role of models, views, templates, and URL routing in a typical request?",
        "intermediate": "How would you optimize a slow Django endpoint that is making too many database queries?",
        "advanced": "How would you structure a Django application for multiple teams while keeping migrations, permissions, and background jobs maintainable?",
    },
    "fastapi": {
        "foundational": "In FastAPI, what do type hints and Pydantic models help you validate or document?",
        "intermediate": "How would you handle authentication, dependency injection, and request validation in a FastAPI service?",
        "advanced": "How would you design async FastAPI endpoints that call external services without overwhelming downstream dependencies?",
    },
    "javascript": {
        "foundational": "In JavaScript, how do promises and async/await change the way you handle asynchronous work?",
        "intermediate": "Explain a production issue where closures, the event loop, or promise handling affected behavior.",
        "advanced": "How would you diagnose and reduce performance bottlenecks in a large JavaScript application?",
    },
    "typescript": {
        "foundational": "In TypeScript, how do interfaces and types help prevent bugs before runtime?",
        "intermediate": "How would you model API responses in TypeScript so UI code handles loading, success, and error states safely?",
        "advanced": "How would you design shared TypeScript types across frontend and backend packages without coupling releases too tightly?",
    },
    "react": {
        "foundational": "In React, how do props, state, and effects work together in a component?",
        "intermediate": "How would you prevent unnecessary rerenders in a React screen with several expensive child components?",
        "advanced": "How would you design state management and data fetching for a complex React product used by multiple teams?",
    },
    "node": {
        "foundational": "In Node.js, what does non-blocking I/O mean and why does it matter for API performance?",
        "intermediate": "How would you structure error handling, validation, and logging in a Node.js API?",
        "advanced": "How would you scale a Node.js service that has CPU-heavy work, long-running jobs, and bursty traffic?",
    },
    "java": {
        "foundational": "In Java, how would you explain object-oriented principles using a project you have built?",
        "intermediate": "How do you approach exception handling, collections, and concurrency in Java services?",
        "advanced": "How would you tune and troubleshoot a Java service with memory pressure and latency spikes?",
    },
    "spring": {
        "foundational": "In Spring Boot, what problem does dependency injection solve?",
        "intermediate": "How would you design a Spring REST API with validation, transactions, and consistent error responses?",
        "advanced": "How would you split a Spring monolith into services while managing data ownership and backward compatibility?",
    },
    "sql": {
        "foundational": "In SQL, how would you decide between an inner join and a left join?",
        "intermediate": "How would you investigate and optimize a slow SQL query in production?",
        "advanced": "How would you design indexes, transactions, and isolation levels for a high-volume transactional system?",
    },
    "mongodb": {
        "foundational": "In MongoDB, when would you embed documents versus reference them?",
        "intermediate": "How would you design indexes and aggregation pipelines for a frequently queried MongoDB collection?",
        "advanced": "How would you plan schema evolution, sharding, and consistency for a large MongoDB workload?",
    },
    "aws": {
        "foundational": "In AWS, how would you choose between EC2, Lambda, and managed container services for an application?",
        "intermediate": "How would you secure an AWS workload using IAM, VPC boundaries, secrets, and logging?",
        "advanced": "How would you design a resilient multi-AZ AWS architecture with rollback and cost controls?",
    },
    "azure": {
        "foundational": "In Azure, how would you choose between App Service, Functions, and container-based hosting?",
        "intermediate": "How would you manage identity, secrets, monitoring, and deployment for an Azure application?",
        "advanced": "How would you design a resilient Azure architecture with private networking and disaster recovery?",
    },
    "gcp": {
        "foundational": "In GCP, how would you choose between Cloud Run, Compute Engine, and Cloud Functions?",
        "intermediate": "How would you manage IAM, service accounts, observability, and deployment for a GCP service?",
        "advanced": "How would you design a resilient GCP architecture that balances reliability, latency, and cost?",
    },
    "docker": {
        "foundational": "In Docker, what belongs in a Dockerfile and what belongs in runtime configuration?",
        "intermediate": "How would you reduce image size and improve build reproducibility for a Dockerized app?",
        "advanced": "How would you design container build, scanning, and promotion workflows for production releases?",
    },
    "kubernetes": {
        "foundational": "In Kubernetes, how do pods, deployments, and services relate to each other?",
        "intermediate": "How would you debug a Kubernetes deployment that starts successfully but receives no traffic?",
        "advanced": "How would you design Kubernetes rollout, autoscaling, and observability practices for a critical service?",
    },
    "devops": {
        "foundational": "In CI/CD, what checks should run before code is promoted to production?",
        "intermediate": "How would you design a pipeline with automated tests, security checks, and rollback support?",
        "advanced": "How would you reduce deployment risk across many services while keeping developer velocity high?",
    },
    "machine learning": {
        "foundational": "In machine learning, how do you recognize overfitting and what would you do about it?",
        "intermediate": "How would you evaluate a model when the dataset is imbalanced and business costs differ by error type?",
        "advanced": "How would you design an ML system with feature pipelines, model monitoring, and drift detection?",
    },
    "llms": {
        "foundational": "For LLM applications, what are embeddings and how are they used in retrieval workflows?",
        "intermediate": "How would you design a RAG pipeline that reduces hallucinations and exposes source evidence?",
        "advanced": "How would you evaluate, monitor, and safely iterate on an LLM feature in production?",
    },
    "php": {
        "foundational": "In PHP, how would you structure request handling and validation for a simple web feature?",
        "intermediate": "How would you improve reliability and maintainability in a PHP application with growing business logic?",
        "advanced": "How would you modernize a large PHP application while controlling release risk and data migration issues?",
    },
    "laravel": {
        "foundational": "In Laravel, what roles do routes, controllers, models, migrations, and middleware play?",
        "intermediate": "How would you use queues, validation, policies, and Eloquent relationships in a Laravel application?",
        "advanced": "How would you scale and observe a Laravel system with background jobs, caching, and high database load?",
    },
    "ruby": {
        "foundational": "In Ruby, how do blocks, modules, and classes help you write expressive code?",
        "intermediate": "How would you structure tests and error handling in a Ruby service or application?",
        "advanced": "How would you improve performance and maintainability in a mature Ruby codebase?",
    },
    "rails": {
        "foundational": "In Rails, how do models, controllers, routes, migrations, and views work together?",
        "intermediate": "How would you prevent N+1 queries and keep business logic manageable in a Rails app?",
        "advanced": "How would you evolve a Rails monolith while improving observability, background jobs, and deployment safety?",
    },
    "go": {
        "foundational": "In Go, how do goroutines, channels, and explicit error handling influence program design?",
        "intermediate": "How would you structure a Go HTTP service with context cancellation, logging, and tests?",
        "advanced": "How would you design a Go service where concurrency, latency, and graceful shutdown are critical?",
    },
    "rust": {
        "foundational": "In Rust, how do ownership, borrowing, and lifetimes help prevent memory bugs?",
        "intermediate": "How would you model errors, async work, and shared state in a Rust application?",
        "advanced": "How would you design a Rust system where safety, throughput, and API ergonomics must be balanced?",
    },
}

CROSS_STACK_QUESTIONS = [
    "Tell me about a production bug you solved in this stack. How did you isolate the cause and verify the fix?",
    "How do you decide what to test at unit, integration, and end-to-end levels for this type of role?",
    "Describe how you would onboard to a legacy codebase using this stack and make your first safe improvement.",
    "How do you handle tradeoffs between delivery speed, code quality, and operational reliability?",
]


def _experience_level(experience: str | None) -> str:
    years_text = extract_years(experience or "")
    if not years_text:
        return "intermediate"
    match = re.search(r"\d+(?:\.\d+)?", years_text)
    years = float(match.group(0)) if match else 3.0
    if years <= 2:
        return "foundational"
    if years <= 5:
        return "intermediate"
    return "advanced"


def extract_technologies(tech_stack: str | None) -> list[str]:
    normalized = normalize_tech_stack(tech_stack or "") or ""
    lowered = f" {normalized.lower()} "
    found: list[str] = []
    if re.search(r"\bmern\b", lowered):
        found.extend(["mongodb", "node", "react"])
    if re.search(r"\bmean\b", lowered):
        found.extend(["mongodb", "node", "javascript"])
    for canonical, aliases in TECH_ALIASES.items():
        if any(
            re.search(rf"(?<![a-z0-9+#.]){re.escape(alias)}(?![a-z0-9+#.])", lowered)
            for alias in aliases
        ):
            if canonical not in found:
                found.append(canonical)
    if found:
        return found

    fallback = [
        piece.strip() for piece in re.split(r",|/|\||;", normalized) if piece.strip()
    ]
    return fallback[:QUESTION_COUNT_MAX]


def display_name(technology: str) -> str:
    return DISPLAY_NAMES.get(technology, technology.title())


def generate_technical_questions(
    tech_stack: str | None,
    experience: str | None = None,
    position: str | None = None,
) -> list[str]:
    """Generate 3-5 stack-aware questions without requiring an LLM."""

    technologies = extract_technologies(tech_stack)
    level = _experience_level(experience)
    target_count = min(
        QUESTION_COUNT_MAX,
        max(QUESTION_COUNT_MIN, len(technologies) or QUESTION_COUNT_MIN),
    )

    questions: list[str] = []
    for tech in technologies:
        template_group = QUESTION_TEMPLATES.get(tech)
        if template_group:
            questions.append(template_group[level])
        else:
            questions.append(
                f"How have you used {display_name(tech)} in a real project, and what tradeoff did you have to make?"
            )
        if len(questions) >= target_count:
            break

    role_hint = f" for a {position} role" if position else ""
    for question in CROSS_STACK_QUESTIONS:
        if len(questions) >= target_count:
            break
        if role_hint and "this stack" in question:
            questions.append(question.replace("this stack", f"this stack{role_hint}"))
        else:
            questions.append(question)

    return questions[:QUESTION_COUNT_MAX]


def parse_question_response(raw_text: str) -> list[str]:
    """Parse a model response containing either a JSON array or numbered list."""

    text = re.sub(r"```(?:json)?|```", "", raw_text or "").strip()
    if not text:
        return []
    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return [str(item).strip() for item in parsed if str(item).strip()]
        if isinstance(parsed, dict) and isinstance(parsed.get("questions"), list):
            return [
                str(item).strip() for item in parsed["questions"] if str(item).strip()
            ]
    except json.JSONDecodeError:
        pass

    questions: list[str] = []
    for line in text.splitlines():
        line = re.sub(r"^\s*(?:[-*]|\d+[.)])\s*", "", line).strip()
        if line.endswith("?") and len(line) > 20:
            questions.append(line)
    return questions


def valid_question_list(questions: Iterable[str]) -> list[str]:
    clean: list[str] = []
    seen: set[str] = set()
    for question in questions:
        item = re.sub(r"\s+", " ", str(question)).strip()
        key = item.lower()
        if not item or key in seen:
            continue
        if len(item) < 20 or len(item) > 300:
            continue
        clean.append(item)
        seen.add(key)
        if len(clean) == QUESTION_COUNT_MAX:
            break
    if len(clean) < QUESTION_COUNT_MIN:
        return []
    return clean
