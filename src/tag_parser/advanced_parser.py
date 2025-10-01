"""
Advanced TAG Parser that combines simplified and full implementations.

This provides a unified interface that can use either the simplified parser
for basic testing or the full sparse matrix implementation for complex parsing.
"""

from __future__ import annotations
from typing import List, Dict, Optional, Any, Union
import warnings

from .grammar import TAGGrammar, ElementaryTree
from .tree_structures import Tree
from .parser import TreeAdjoiningGrammarParser as SimplifiedParser
from .full_parser import FullTAGParser


class AdvancedTAGParser:
    """
    Advanced TAG Parser with multiple implementation backends.
    
    This class provides a unified interface that can switch between
    simplified and full implementations based on parsing requirements.
    """
    
    def __init__(
        self, 
        grammar: TAGGrammar, 
        distinguished_symbol: str,
        use_full_implementation: bool = True,
        fallback_on_error: bool = True
    ) -> None:
        """
        Initialize advanced parser.
        
        Args:
            grammar: TAG grammar to use
            distinguished_symbol: Root symbol for sentences
            use_full_implementation: Whether to use full sparse matrix implementation
            fallback_on_error: Whether to fallback to simplified parser on errors
        """
        self.grammar = grammar
        self.distinguished_symbol = distinguished_symbol
        self.use_full_implementation = use_full_implementation
        self.fallback_on_error = fallback_on_error
        
        self.full_parser: Optional[FullTAGParser] = None
        self.simplified_parser: Optional[SimplifiedParser] = None
        self.active_parser: str = "none"
        
        self._initialize_parsers()
        
    def _initialize_parsers(self) -> None:
        """Initialize the appropriate parser implementation."""
        try:
            if self.use_full_implementation:
                self.full_parser = FullTAGParser(self.grammar, self.distinguished_symbol)
                self.active_parser = "full"
            else:
                self.simplified_parser = SimplifiedParser(self.grammar, self.distinguished_symbol)
                self.active_parser = "simplified"
                
        except Exception as e:
            warnings.warn(f"Failed to initialize preferred parser: {e}")
            
            if self.fallback_on_error:
                try:
                    self.simplified_parser = SimplifiedParser(self.grammar, self.distinguished_symbol)
                    self.active_parser = "simplified"
                    warnings.warn("Falling back to simplified parser")
                except Exception as fallback_error:
                    raise RuntimeError(f"Both parsers failed to initialize: {e}, {fallback_error}")
            else:
                raise
                
    def restart(self) -> None:
        """Reset parser to initial state."""
        if self.active_parser == "full" and self.full_parser:
            self.full_parser.restart()
        elif self.active_parser == "simplified" and self.simplified_parser:
            self.simplified_parser.restart()
            
    def predict(self) -> List[str]:
        """Get list of tokens that can be input next."""
        try:
            if self.active_parser == "full" and self.full_parser:
                return self.full_parser.predict()
            elif self.active_parser == "simplified" and self.simplified_parser:
                return self.simplified_parser.predict()
        except Exception as e:
            warnings.warn(f"Error in predict: {e}")
            if self.fallback_on_error and self.active_parser == "full":
                return self._fallback_predict()
                
        return []
        
    def input(self, token: str) -> bool:
        """Process input token."""
        try:
            if self.active_parser == "full" and self.full_parser:
                return self.full_parser.input(token)
            elif self.active_parser == "simplified" and self.simplified_parser:
                return self.simplified_parser.input(token)
        except Exception as e:
            warnings.warn(f"Error in input processing: {e}")
            if self.fallback_on_error and self.active_parser == "full":
                return self._fallback_input(token)
                
        return False
        
    def get_parse_trees(self) -> List[Tree]:
        """Get current parse trees."""
        try:
            if self.active_parser == "full" and self.full_parser:
                return self.full_parser.get_parse_trees()
            elif self.active_parser == "simplified" and self.simplified_parser:
                return self.simplified_parser.get_parse_trees()
        except Exception as e:
            warnings.warn(f"Error getting parse trees: {e}")
            
        return []
        
    def terminate(self) -> List[Tree]:
        """Get completed parse trees."""
        try:
            if self.active_parser == "full" and self.full_parser:
                return self.full_parser.terminate()
            elif self.active_parser == "simplified" and self.simplified_parser:
                return self.simplified_parser.terminate()
        except Exception as e:
            warnings.warn(f"Error in termination: {e}")
            
        return []
        
    def num_states(self) -> int:
        """Get number of active parsing states."""
        try:
            if self.active_parser == "full" and self.full_parser:
                return self.full_parser.num_states()
            elif self.active_parser == "simplified" and self.simplified_parser:
                return self.simplified_parser.num_states()
        except Exception as e:
            warnings.warn(f"Error getting state count: {e}")
            
        return 0
        
    def _fallback_predict(self) -> List[str]:
        """Fallback prediction using simplified parser."""
        if not self.simplified_parser:
            self.simplified_parser = SimplifiedParser(self.grammar, self.distinguished_symbol)
            
        self.active_parser = "simplified"
        warnings.warn("Switched to simplified parser for prediction")
        return self.simplified_parser.predict()
        
    def _fallback_input(self, token: str) -> bool:
        """Fallback input processing using simplified parser."""
        if not self.simplified_parser:
            self.simplified_parser = SimplifiedParser(self.grammar, self.distinguished_symbol)
            
        self.active_parser = "simplified"  
        warnings.warn("Switched to simplified parser for input processing")
        return self.simplified_parser.input(token)
        
    def get_parser_info(self) -> Dict[str, Any]:
        """Get information about the active parser."""
        return {
            'active_parser': self.active_parser,
            'full_parser_available': self.full_parser is not None,
            'simplified_parser_available': self.simplified_parser is not None,
            'use_full_implementation': self.use_full_implementation,
            'fallback_on_error': self.fallback_on_error,
            'num_states': self.num_states(),
            'distinguished_symbol': self.distinguished_symbol,
            'grammar_trees': self.grammar.num_trees()
        }
        
    def force_implementation(self, implementation: str) -> bool:
        """
        Force switch to specific implementation.
        
        Args:
            implementation: Either "full" or "simplified"
            
        Returns:
            True if switch was successful
        """
        if implementation == "full":
            try:
                if not self.full_parser:
                    self.full_parser = FullTAGParser(self.grammar, self.distinguished_symbol)
                self.active_parser = "full"
                return True
            except Exception as e:
                warnings.warn(f"Could not switch to full implementation: {e}")
                return False
                
        elif implementation == "simplified":
            try:
                if not self.simplified_parser:
                    self.simplified_parser = SimplifiedParser(self.grammar, self.distinguished_symbol)
                self.active_parser = "simplified"
                return True
            except Exception as e:
                warnings.warn(f"Could not switch to simplified implementation: {e}")
                return False
        else:
            warnings.warn(f"Unknown implementation: {implementation}")
            return False