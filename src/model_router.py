"""
Model Router - Dynamic LLM selection based on task type.

Routes requests to optimal models based on:
- Task complexity (simple/medium/complex)
- Cost sensitivity (budget-aware routing)
- Language preference (Chinese/English)
- Capability requirements (code/reasoning/analysis)
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional


class TaskType(Enum):
    """Classification of agent tasks."""
    CODE_GENERATION = "code_generation"
    COMPLEX_REASONING = "complex_reasoning"
    DATA_ANALYSIS = "data_analysis"
    QUICK_QUERY = "quick_query"
    CHINESE_CONTENT = "chinese_content"
    COST_SENSITIVE = "cost_sensitive"


class ModelTier(Enum):
    """Model cost/performance tiers."""
    PREMIUM = "premium"      # Best quality, highest cost
    BALANCED = "balanced"    # Good quality, moderate cost
    ECONOMY = "economy"      # Acceptable quality, lowest cost


@dataclass
class ModelConfig:
    """Configuration for a model endpoint."""
    name: str               # Display name
    model_id: str           # API model identifier
    tier: ModelTier         # Cost tier
    max_tokens: int = 4096
    temperature: float = 0.7
    supports_tools: bool = True
    context_window: int = 128000


# Pre-configured model registry
MODEL_REGISTRY: dict[str, ModelConfig] = {
    "gpt4o": ModelConfig(
        name="GPT-4o",
        model_id="openai/gpt-4o",
        tier=ModelTier.BALANCED,
        max_tokens=4096,
        temperature=0.7,
        supports_tools=True,
        context_window=128000,
    ),
    "gpt4o_mini": ModelConfig(
        name="GPT-4o-mini",
        model_id="openai/gpt-4o-mini",
        tier=ModelTier.ECONOMY,
        max_tokens=4096,
        temperature=0.7,
        supports_tools=True,
        context_window=128000,
    ),
    "claude_sonnet": ModelConfig(
        name="Claude 3.5 Sonnet",
        model_id="anthropic/claude-3.5-sonnet",
        tier=ModelTier.PREMIUM,
        max_tokens=8192,
        temperature=0.5,
        supports_tools=True,
        context_window=200000,
    ),
    "deepseek": ModelConfig(
        name="DeepSeek V3",
        model_id="deepseek/deepseek-chat",
        tier=ModelTier.BALANCED,
        max_tokens=8192,
        temperature=0.7,
        supports_tools=True,
        context_window=64000,
    ),
}


class ModelRouter:
    """
    Dynamic model router that selects the optimal model for each task.

    Routing strategy:
    - Complex reasoning & code → Premium models (Claude)
    - Standard analysis → Balanced models (GPT-4o)
    - Quick/batch tasks → Economy models (GPT-4o-mini)
    - Chinese content → DeepSeek (best Chinese understanding)
    """

    # Task-to-model mapping
    ROUTING_TABLE: dict[TaskType, str] = {
        TaskType.COMPLEX_REASONING: "claude_sonnet",
        TaskType.CODE_GENERATION: "gpt4o",
        TaskType.DATA_ANALYSIS: "gpt4o",
        TaskType.QUICK_QUERY: "gpt4o_mini",
        TaskType.CHINESE_CONTENT: "deepseek",
        TaskType.COST_SENSITIVE: "gpt4o_mini",
    }

    def __init__(self, budget_mode: bool = False):
        """
        Initialize the router.

        Args:
            budget_mode: If True, prefer economy models when possible.
        """
        self.budget_mode = budget_mode
        self._usage_stats: dict[str, int] = {}

    def select_model(self, task_type: TaskType) -> ModelConfig:
        """
        Select the best model for a given task type.

        Args:
            task_type: The classification of the current task.

        Returns:
            ModelConfig for the selected model.
        """
        model_key = self.ROUTING_TABLE.get(task_type, "gpt4o")

        # Budget mode: downgrade premium to balanced
        if self.budget_mode and MODEL_REGISTRY[model_key].tier == ModelTier.PREMIUM:
            model_key = "gpt4o"

        config = MODEL_REGISTRY[model_key]
        self._usage_stats[model_key] = self._usage_stats.get(model_key, 0) + 1
        return config

    def get_usage_stats(self) -> dict[str, int]:
        """Return usage statistics for all models."""
        return dict(self._usage_stats)

    def estimate_cost(self, task_type: TaskType, input_tokens: int) -> float:
        """
        Estimate API cost for a task.

        Rough pricing (per 1M tokens):
        - Premium: $15 / $75 (input/output)
        - Balanced: $5 / $15
        - Economy: $0.15 / $0.60

        Args:
            task_type: Type of task.
            input_tokens: Estimated input token count.

        Returns:
            Estimated cost in USD.
        """
        config = self.select_model(task_type)
        output_tokens = min(config.max_tokens, input_tokens * 2)

        price_map = {
            ModelTier.PREMIUM: (15, 75),
            ModelTier.BALANCED: (5, 15),
            ModelTier.ECONOMY: (0.15, 0.60),
        }
        in_price, out_price = price_map[config.tier]

        return (input_tokens * in_price + output_tokens * out_price) / 1_000_000


# Singleton instance for global use
router = ModelRouter()
