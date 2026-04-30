"""
Base Agent - Abstract base class for all agents.

Defines the common interface that every agent must implement:
- Task execution with model routing
- Structured output parsing
- Cost tracking
- Error handling with retry logic
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional

from .model_router import ModelRouter, TaskType


@dataclass
class AgentResult:
    """Standardized result from any agent execution."""
    success: bool
    content: str = ""
    data: dict[str, Any] = field(default_factory=dict)
    model_used: str = ""
    tokens_used: int = 0
    cost_usd: float = 0.0
    latency_ms: int = 0
    error: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "success": self.success,
            "content": self.content,
            "data": self.data,
            "model_used": self.model_used,
            "tokens_used": self.tokens_used,
            "cost_usd": self.cost_usd,
            "latency_ms": self.latency_ms,
            "error": self.error,
            "timestamp": self.timestamp,
        }


class BaseAgent(ABC):
    """
    Abstract base class for AI agents.

    All agents inherit from this class and implement the `execute` method.
    The base class provides:
    - Model selection via ModelRouter
    - Token/cost tracking
    - Retry logic for transient failures
    - Standardized result format
    """

    def __init__(
        self,
        name: str,
        task_type: TaskType,
        router: Optional[ModelRouter] = None,
        max_retries: int = 3,
    ):
        """
        Initialize agent.

        Args:
            name: Human-readable agent name.
            task_type: Primary task type for model routing.
            router: Shared model router instance (uses global if None).
            max_retries: Number of retry attempts on failure.
        """
        self.name = name
        self.task_type = task_type
        self.router = router or ModelRouter()
        self.max_retries = max_retries
        self._total_tokens = 0
        self._total_cost = 0.0
        self._execution_count = 0

    @abstractmethod
    def _build_prompt(self, **kwargs) -> str:
        """Build the prompt for this agent's specific task."""
        ...

    @abstractmethod
    def _parse_response(self, raw_response: str) -> dict[str, Any]:
        """Parse the LLM response into structured data."""
        ...

    def execute(self, **kwargs) -> AgentResult:
        """
        Execute the agent's primary task.

        This method handles:
        1. Prompt construction
        2. Model selection and API call
        3. Response parsing
        4. Error handling with retries

        Args:
            **kwargs: Task-specific parameters.

        Returns:
            AgentResult with standardized output.
        """
        import time
        start_time = time.time()

        # Select optimal model for this task
        model_config = self.router.select_model(self.task_type)

        # Build the prompt
        prompt = self._build_prompt(**kwargs)

        # Execute with retry logic
        last_error = None
        for attempt in range(self.max_retries):
            try:
                raw_response = self._call_llm(
                    prompt=prompt,
                    model_config=model_config,
                )
                parsed_data = self._parse_response(raw_response)

                latency = int((time.time() - start_time) * 1000)
                result = AgentResult(
                    success=True,
                    content=raw_response,
                    data=parsed_data,
                    model_used=model_config.model_id,
                    latency_ms=latency,
                )

                self._track_usage(result)
                return result

            except Exception as e:
                last_error = str(e)
                if attempt < self.max_retries - 1:
                    continue

        # All retries exhausted
        latency = int((time.time() - start_time) * 1000)
        return AgentResult(
            success=False,
            error=f"Failed after {self.max_retries} attempts: {last_error}",
            model_used=model_config.model_id,
            latency_ms=latency,
        )

    def _call_llm(self, prompt: str, model_config) -> str:
        """
        Make an API call to the selected LLM.

        Args:
            prompt: The formatted prompt to send.
            model_config: Selected model configuration.

        Returns:
            Raw text response from the LLM.

        Raises:
            Exception: If the API call fails.
        """
        from langchain_openai import ChatOpenAI
        import os

        llm = ChatOpenAI(
            model=model_config.model_id,
            temperature=model_config.temperature,
            max_tokens=model_config.max_tokens,
            base_url=os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1"),
            api_key=os.getenv("OPENAI_API_KEY"),
        )

        response = llm.invoke(prompt)
        return response.content

    def _track_usage(self, result: AgentResult) -> None:
        """Update usage statistics after a successful execution."""
        self._total_tokens += result.tokens_used
        self._total_cost += result.cost_usd
        self._execution_count += 1

    def get_stats(self) -> dict[str, Any]:
        """Return agent usage statistics."""
        return {
            "agent_name": self.name,
            "task_type": self.task_type.value,
            "total_executions": self._execution_count,
            "total_tokens": self._total_tokens,
            "total_cost_usd": round(self._total_cost, 4),
            "avg_cost_per_call": round(
                self._total_cost / max(1, self._execution_count), 4
            ),
        }

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name={self.name}, type={self.task_type.value})>"
