"""
Dependency Injection with aioinject

This module demonstrates OmniBot's dependency injection pattern using aioinject
for loose coupling, testability, and lifecycle management.

Key Benefits:
- Testable (inject mocks in tests)
- Configurable (dev vs prod dependencies)
- Clear dependency graph
- Automatic lifecycle management (singletons, scoped instances)
"""

import aioinject
from aioinject import Inject
from typing import Annotated


# ============================================================================
# Services (Dependencies)
# ============================================================================

class DatabaseController:
    """Multi-tenant database controller (singleton)."""

    def __init__(self):
        self.engines = {}
        print("✅ DatabaseController initialized (singleton)")

    async def get_session(self, tenant: str):
        """Get database session for tenant."""
        return f"Session for {tenant}"


class EmbeddingModel:
    """Sentence transformer embedding model (singleton)."""

    def __init__(self):
        self.model_name = "all-mpnet-base-v2"
        print(f"✅ EmbeddingModel loaded: {self.model_name} (singleton)")

    def encode(self, text: str) -> list[float]:
        """Generate embedding for text."""
        # Simplified - real implementation uses sentence-transformers
        return [0.1, 0.2, 0.3]


class LLMOrchestrator:
    """LLM orchestration service (scoped per request)."""

    def __init__(self, model_provider: str = "openai"):
        self.model_provider = model_provider
        print(f"✅ LLMOrchestrator created: {model_provider} (scoped)")

    async def execute(self, prompt: str) -> str:
        """Execute LLM request."""
        return f"Response from {self.model_provider}"


class FAQService:
    """FAQ matching service (scoped per request)."""

    def __init__(self, database: DatabaseController):
        """
        Initialize with injected database controller.

        Args:
            database: Injected DatabaseController (singleton)
        """
        self.database = database
        print("✅ FAQService created (scoped, injected DatabaseController)")

    async def get_faqs(self, tenant: str) -> list[str]:
        """Get FAQs for tenant."""
        session = await self.database.get_session(tenant)
        return [f"FAQ from {session}"]


class FlowAssistantService:
    """
    Main orchestrator service with multiple dependencies.

    Demonstrates constructor injection pattern.
    """

    def __init__(
        self,
        database: DatabaseController,
        embedding_model: EmbeddingModel,
        llm_orchestrator: LLMOrchestrator,
        faq_service: FAQService,
    ):
        """
        Initialize with all dependencies injected.

        Args:
            database: Singleton database controller
            embedding_model: Singleton embedding model
            llm_orchestrator: Scoped LLM orchestrator
            faq_service: Scoped FAQ service
        """
        self.database = database
        self.embedding_model = embedding_model
        self.llm_orchestrator = llm_orchestrator
        self.faq_service = faq_service
        print("✅ FlowAssistantService created with all dependencies")

    async def process_message(self, tenant: str, message: str) -> str:
        """Process user message using injected services."""
        # Use FAQ service (which uses database)
        faqs = await self.faq_service.get_faqs(tenant)

        # Use embedding model
        embedding = self.embedding_model.encode(message)

        # Use LLM orchestrator
        response = await self.llm_orchestrator.execute(message)

        return f"Processed: {response}"


# ============================================================================
# Dependency Container Configuration
# ============================================================================

async def create_container() -> aioinject.Container:
    """
    Configure dependency injection container.

    Lifecycle scopes:
    - singleton: Created once, shared across all requests
    - scoped: Created per request/context
    - transient: Created every time injected (rarely used)
    """
    container = aioinject.Container()

    # Register singletons (shared across all requests)
    container.register(
        DatabaseController,
        singleton=True,  # Single instance
    )

    container.register(
        EmbeddingModel,
        singleton=True,  # Single instance (heavy model)
    )

    # Register scoped services (created per request context)
    container.register(
        LLMOrchestrator,
        scoped=True,  # New instance per request
    )

    container.register(
        FAQService,
        scoped=True,  # New instance per request
    )

    container.register(
        FlowAssistantService,
        scoped=True,  # New instance per request
    )

    # Initialize singletons immediately
    async with container.context() as ctx:
        await ctx.resolve(DatabaseController)
        await ctx.resolve(EmbeddingModel)

    return container


# ============================================================================
# GraphQL Resolver with Dependency Injection
# ============================================================================

from aioinject.ext.strawberry import inject
import strawberry


@strawberry.type
class Query:
    """GraphQL queries with dependency injection."""

    @strawberry.field
    @inject  # Enables automatic dependency injection
    async def process_query(
        self,
        message: str,
        # Type annotation tells aioinject what to inject
        flow_service: Annotated[FlowAssistantService, Inject],
    ) -> str:
        """
        Process user query with injected FlowAssistantService.

        The @inject decorator automatically:
        1. Resolves FlowAssistantService from container
        2. Recursively resolves all its dependencies
        3. Injects the fully constructed service
        4. Manages lifecycle (cleanup after request)

        Args:
            message: User query
            flow_service: Auto-injected FlowAssistantService

        Returns:
            Processed response
        """
        tenant = "company_a"  # Would come from JWT in real app
        response = await flow_service.process_message(tenant, message)
        return response


# ============================================================================
# Manual Resolution (for Testing)
# ============================================================================

async def manual_resolution_example():
    """Demonstrate manual dependency resolution (useful for testing)."""

    # Create container
    container = await create_container()

    # Resolve services manually
    async with container.context() as ctx:
        # Resolve FlowAssistantService (automatically resolves all dependencies)
        flow_service = await ctx.resolve(FlowAssistantService)

        # Use the service
        response = await flow_service.process_message("company_a", "Hello")
        print(f"Response: {response}")


# ============================================================================
# Testing with Mock Dependencies
# ============================================================================

class MockLLMOrchestrator:
    """Mock LLM for testing (no API calls)."""

    def __init__(self):
        self.model_provider = "mock"

    async def execute(self, prompt: str) -> str:
        """Return mock response."""
        return "Mock response"


async def testing_example():
    """Demonstrate dependency injection for testing."""

    # Create test container with mock
    test_container = aioinject.Container()

    # Register real services
    test_container.register(DatabaseController, singleton=True)
    test_container.register(EmbeddingModel, singleton=True)

    # Register MOCK LLM (no real API calls in tests)
    test_container.register(
        LLMOrchestrator,
        instance=MockLLMOrchestrator(),  # Use mock instead
    )

    test_container.register(FAQService, scoped=True)
    test_container.register(FlowAssistantService, scoped=True)

    # Test with mock dependencies
    async with test_container.context() as ctx:
        flow_service = await ctx.resolve(FlowAssistantService)
        response = await flow_service.process_message("test_tenant", "test")

        assert response == "Processed: Mock response"
        print("✅ Test passed with mock dependencies")


# ============================================================================
# Benefits of Dependency Injection
# ============================================================================

"""
WHY DEPENDENCY INJECTION?

1. **Testability:**
   - Inject mocks in unit tests (no API calls, no database)
   - Test each component in isolation
   - Fast, reliable tests

2. **Flexibility:**
   - Swap implementations without changing code
   - Dev vs Prod configurations
   - A/B testing (different LLM providers)

3. **Lifecycle Management:**
   - Singletons: Heavy resources (DB, models)
   - Scoped: Per-request instances
   - Automatic cleanup

4. **Clear Dependencies:**
   - Constructor shows what service needs
   - No hidden global state
   - Easy to understand component relationships

5. **Avoid Circular Dependencies:**
   - DI container resolves complex dependency graphs
   - No manual initialization order

BEFORE (tightly coupled):

    class FlowAssistantService:
        def __init__(self):
            self.database = DatabaseController()  # Hard-coded!
            self.llm = LLMOrchestrator()  # Can't mock!

AFTER (loosely coupled):

    class FlowAssistantService:
        def __init__(
            self,
            database: DatabaseController,  # Injected
            llm: LLMOrchestrator,  # Injected (can be mock)
        ):
            self.database = database
            self.llm = llm

TESTING:

    # Production
    container.register(LLMOrchestrator, instance=RealLLM())

    # Testing
    container.register(LLMOrchestrator, instance=MockLLM())

    # No code changes needed!
"""


# ============================================================================
# Usage in FastAPI/Strawberry
# ============================================================================

"""
INTEGRATION WITH FASTAPI:

from fastapi import FastAPI
from aioinject.ext.fastapi import inject

app = FastAPI()
app.state.container = await create_container()

@app.post("/query")
@inject
async def process_query(
    message: str,
    flow_service: Annotated[FlowAssistantService, Inject],
):
    return await flow_service.process_message("tenant", message)


INTEGRATION WITH STRAWBERRY GRAPHQL:

import strawberry
from strawberry.fastapi import GraphQLRouter

schema = strawberry.Schema(query=Query)

graphql_app = GraphQLRouter(
    schema,
    context_getter=lambda: {"container": container},
)

app.include_router(graphql_app, prefix="/graphql")


The @inject decorator automatically:
1. Gets container from FastAPI app.state or Strawberry context
2. Resolves dependencies
3. Injects into function
4. Cleans up after request
"""

# ============================================================================
# Main Example
# ============================================================================

async def main():
    """Run dependency injection examples."""
    print("\\n=== Manual Resolution Example ===")
    await manual_resolution_example()

    print("\\n=== Testing with Mocks Example ===")
    await testing_example()


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
