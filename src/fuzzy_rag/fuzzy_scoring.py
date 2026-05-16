"""
Fuzzy logic scoring module for Fuzzy RAG.

This module implements:
- Membership functions for fuzzy attributes
- Fuzzy inference rules
- Defuzzification methods
- Explicable scoring with rule explanations
"""

from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
import numpy as np
from loguru import logger

from .config import config, FuzzyTerms


@dataclass
class FuzzyRule:
    """
    Represents a fuzzy rule with activation and explanation.
    
    Attributes:
        name: Rule name/identifier
        activation: Rule activation strength [0, 1]
        explanation: Human-readable explanation
        weight: Rule weight in final aggregation
    """
    name: str
    activation: float
    explanation: str
    weight: float


class MembershipFunctions:
    """
    Membership functions for fuzzy logic.
    
    Implements triangular and trapezoidal membership functions
    for linguistic terms: low, medium, high, very_high.
    """
    
    @staticmethod
    def low(value: float, threshold: float = None) -> float:
        """
        Membership function for 'low' linguistic term.
        Triangular: 1.0 at 0, decreases to 0 at threshold.
        
        Args:
            value: Input value in [0, 1]
            threshold: Point where membership = 0 (default from config)
        
        Returns:
            Membership degree in [0, 1]
        """
        threshold = threshold or config.fuzzy_low_threshold
        if value <= 0:
            return 1.0
        elif value >= threshold:
            return 0.0
        else:
            return 1.0 - (value / threshold)
    
    @staticmethod
    def medium(value: float, low_threshold: float = None, high_threshold: float = None) -> float:
        """
        Membership function for 'medium' linguistic term.
        Triangular: peaks at midpoint between thresholds.
        
        Args:
            value: Input value in [0, 1]
            low_threshold: Lower bound (default from config)
            high_threshold: Upper bound (default from config)
        
        Returns:
            Membership degree in [0, 1]
        """
        low_threshold = low_threshold or config.fuzzy_low_threshold
        high_threshold = high_threshold or config.fuzzy_high_threshold
        midpoint = (low_threshold + high_threshold) / 2
        
        if value <= low_threshold or value >= high_threshold:
            return 0.0
        elif value <= midpoint:
            # Rising edge
            return (value - low_threshold) / (midpoint - low_threshold)
        else:
            # Falling edge
            return (high_threshold - value) / (high_threshold - midpoint)
    
    @staticmethod
    def high(value: float, threshold: float = None) -> float:
        """
        Membership function for 'high' linguistic term.
        Triangular: 0 at threshold, increases to 1.0 at 1.0.
        
        Args:
            value: Input value in [0, 1]
            threshold: Point where membership starts (default from config)
        
        Returns:
            Membership degree in [0, 1]
        """
        threshold = threshold or config.fuzzy_high_threshold
        if value >= 1.0:
            return 1.0
        elif value <= threshold:
            return 0.0
        else:
            return (value - threshold) / (1.0 - threshold)
    
    @staticmethod
    def very_high(value: float, threshold: float = None) -> float:
        """
        Membership function for 'very high' linguistic term.
        Trapezoidal: starts at threshold, reaches 1.0 at 0.9.
        
        Args:
            value: Input value in [0, 1]
            threshold: Point where membership starts (default 0.8)
        
        Returns:
            Membership degree in [0, 1]
        """
        threshold = threshold or 0.8
        if value >= 0.9:
            return 1.0
        elif value <= threshold:
            return 0.0
        else:
            return (value - threshold) / (0.9 - threshold)


class FuzzyInferenceSystem:
    """
    Fuzzy inference system for document relevance scoring.
    
    Implements Mamdani-style fuzzy inference with:
    - T-norm (min) for AND operations
    - T-conorm (max) for OR operations
    - Weighted average defuzzification
    """
    
    def __init__(self):
        """Initialize fuzzy inference system."""
        self.mf = MembershipFunctions()
        logger.debug("FuzzyInferenceSystem initialized")
    
    def rule_high_sim_high_auth(
        self,
        similarity: float,
        authority: float
    ) -> FuzzyRule:
        """
        Rule 1: IF similarity is high AND authority is high,
        THEN relevance is very high.
        
        Args:
            similarity: Similarity score [0, 1]
            authority: Authority score [0, 1]
        
        Returns:
            FuzzyRule with activation and explanation
        """
        sim_high = self.mf.high(similarity)
        auth_high = self.mf.high(authority)
        
        # T-norm (min) for AND
        activation = min(sim_high, auth_high) * config.rule_weight_high_sim_high_auth
        
        explanation = (
            f"High similarity ({sim_high:.2f}) AND high authority ({auth_high:.2f}) "
            f"→ Very high relevance (activation: {activation:.3f})"
        )
        
        return FuzzyRule(
            name="high_sim_high_auth",
            activation=activation,
            explanation=explanation,
            weight=config.rule_weight_high_sim_high_auth
        )
    
    def rule_high_sim_high_fresh(
        self,
        similarity: float,
        freshness: float
    ) -> FuzzyRule:
        """
        Rule 2: IF similarity is high AND freshness is high,
        THEN relevance is very high.
        
        Args:
            similarity: Similarity score [0, 1]
            freshness: Freshness score [0, 1]
        
        Returns:
            FuzzyRule with activation and explanation
        """
        sim_high = self.mf.high(similarity)
        fresh_high = self.mf.high(freshness)
        
        activation = min(sim_high, fresh_high) * config.rule_weight_high_sim_high_fresh
        
        explanation = (
            f"High similarity ({sim_high:.2f}) AND high freshness ({fresh_high:.2f}) "
            f"→ Very high relevance (activation: {activation:.3f})"
        )
        
        return FuzzyRule(
            name="high_sim_high_fresh",
            activation=activation,
            explanation=explanation,
            weight=config.rule_weight_high_sim_high_fresh
        )
    
    def rule_med_sim_high_auth_fresh(
        self,
        similarity: float,
        authority: float,
        freshness: float
    ) -> FuzzyRule:
        """
        Rule 3: IF similarity is medium AND authority is high AND freshness is high,
        THEN relevance is high.
        
        Args:
            similarity: Similarity score [0, 1]
            authority: Authority score [0, 1]
            freshness: Freshness score [0, 1]
        
        Returns:
            FuzzyRule with activation and explanation
        """
        sim_med = self.mf.medium(similarity)
        auth_high = self.mf.high(authority)
        fresh_high = self.mf.high(freshness)
        
        # T-norm (min) for multiple ANDs
        activation = min(sim_med, auth_high, fresh_high) * config.rule_weight_med_sim_high_auth_fresh
        
        explanation = (
            f"Medium similarity ({sim_med:.2f}) AND high authority ({auth_high:.2f}) "
            f"AND high freshness ({fresh_high:.2f}) → High relevance (activation: {activation:.3f})"
        )
        
        return FuzzyRule(
            name="med_sim_high_auth_fresh",
            activation=activation,
            explanation=explanation,
            weight=config.rule_weight_med_sim_high_auth_fresh
        )
    
    def rule_simple_query_low_complex(
        self,
        query_preference_simple: float,
        complexity: float
    ) -> FuzzyRule:
        """
        Rule 4: IF query prefers simple AND complexity is low,
        THEN relevance bonus.
        
        Args:
            query_preference_simple: Query simplicity preference [0, 1]
            complexity: Document complexity [0, 1]
        
        Returns:
            FuzzyRule with activation and explanation
        """
        pref_simple = query_preference_simple  # Already a membership value
        complex_low = self.mf.low(complexity)
        
        activation = min(pref_simple, complex_low) * config.rule_weight_simple_query_low_complex
        
        explanation = (
            f"Simple query preference ({pref_simple:.2f}) AND low complexity ({complex_low:.2f}) "
            f"→ Relevance bonus (activation: {activation:.3f})"
        )
        
        return FuzzyRule(
            name="simple_query_low_complex",
            activation=activation,
            explanation=explanation,
            weight=config.rule_weight_simple_query_low_complex
        )
    
    def rule_low_sim_cap(
        self,
        similarity: float,
        authority: float,
        freshness: float
    ) -> FuzzyRule:
        """
        Rule 5: IF similarity is low, THEN cap relevance to medium,
        UNLESS authority is very high AND freshness is very high.
        
        Args:
            similarity: Similarity score [0, 1]
            authority: Authority score [0, 1]
            freshness: Freshness score [0, 1]
        
        Returns:
            FuzzyRule with activation and explanation
        """
        sim_low = self.mf.low(similarity)
        auth_very_high = self.mf.very_high(authority)
        fresh_very_high = self.mf.very_high(freshness)
        
        # Exception: very high authority AND freshness can override
        exception = min(auth_very_high, fresh_very_high)
        
        # Cap activation if similarity is low and no exception
        activation = sim_low * (1.0 - exception) * config.rule_weight_low_sim_cap
        
        explanation = (
            f"Low similarity ({sim_low:.2f}) → Cap relevance "
            f"(exception: auth={auth_very_high:.2f}, fresh={fresh_very_high:.2f}, "
            f"activation: {activation:.3f})"
        )
        
        return FuzzyRule(
            name="low_sim_cap",
            activation=activation,
            explanation=explanation,
            weight=config.rule_weight_low_sim_cap
        )
    
    def infer(
        self,
        similarity: float,
        authority: float,
        freshness: float,
        complexity: float,
        query_preference_simple: float = 0.0
    ) -> Tuple[float, List[FuzzyRule]]:
        """
        Perform fuzzy inference to compute relevance score.
        
        Args:
            similarity: Vector similarity score [0, 1]
            authority: Authority score [0, 1]
            freshness: Freshness score [0, 1]
            complexity: Complexity score [0, 1]
            query_preference_simple: Query simplicity preference [0, 1]
        
        Returns:
            Tuple of (fuzzy_relevance_score, list_of_triggered_rules)
        """
        # Apply all rules
        rules = [
            self.rule_high_sim_high_auth(similarity, authority),
            self.rule_high_sim_high_fresh(similarity, freshness),
            self.rule_med_sim_high_auth_fresh(similarity, authority, freshness),
            self.rule_simple_query_low_complex(query_preference_simple, complexity),
            self.rule_low_sim_cap(similarity, authority, freshness),
        ]
        
        # Filter rules with significant activation (> 0.01)
        triggered_rules = [r for r in rules if r.activation > 0.01]
        
        # Defuzzification: weighted average
        if not triggered_rules:
            # No rules triggered, return base similarity
            fuzzy_score = similarity
            logger.debug("No rules triggered, using base similarity")
        else:
            # Compute weighted sum
            total_activation = sum(r.activation for r in triggered_rules)
            
            if total_activation > 0:
                # Weighted average of activations
                fuzzy_score = total_activation
                
                # Ensure score is in [0, 1]
                fuzzy_score = np.clip(fuzzy_score, 0.0, 1.0)
            else:
                fuzzy_score = similarity
        
        logger.debug(
            f"Fuzzy inference: sim={similarity:.3f}, auth={authority:.3f}, "
            f"fresh={freshness:.3f}, complex={complexity:.3f} → score={fuzzy_score:.3f} "
            f"({len(triggered_rules)} rules triggered)"
        )
        
        return fuzzy_score, triggered_rules


# Global fuzzy inference system instance
_fis: FuzzyInferenceSystem = None


def get_fuzzy_inference_system() -> FuzzyInferenceSystem:
    """
    Get or create global fuzzy inference system instance.
    
    Returns:
        FuzzyInferenceSystem instance
    """
    global _fis
    
    if _fis is None:
        _fis = FuzzyInferenceSystem()
    
    return _fis


def compute_fuzzy_score(
    similarity: float,
    authority: float,
    freshness: float,
    complexity: float,
    query_preference_simple: float = 0.0
) -> Tuple[float, List[FuzzyRule]]:
    """
    Convenience function to compute fuzzy relevance score.
    
    Args:
        similarity: Vector similarity [0, 1]
        authority: Authority score [0, 1]
        freshness: Freshness score [0, 1]
        complexity: Complexity score [0, 1]
        query_preference_simple: Query simplicity preference [0, 1]
    
    Returns:
        Tuple of (fuzzy_score, triggered_rules)
    """
    fis = get_fuzzy_inference_system()
    return fis.infer(similarity, authority, freshness, complexity, query_preference_simple)

# Made with Bob
