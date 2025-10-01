"""
English-like examples for intuitive understanding of the TAG parser.

This module provides readable English examples that correspond to the
abstract mini-grammar from the paper, making it easier for users to
understand the parsing concepts.
"""

from typing import Dict, List, Tuple, Optional
from tag_parser.grammar import TAGGrammar, ElementaryTree


def create_english_mini_grammar() -> TAGGrammar:
    """
    Creates an English-like version of the paper's mini-grammar.
    
    Maps the abstract tokens to English-like equivalents:
    - "r" -> reading-related words ("reads", "book") 
    - "s" -> subject-related words ("student", "quickly")
    - "R" -> "sentence" (the root/distinguished symbol)
    - "a" -> "action" (action-related phrases)
    - "o" -> "optional" (optional modifiers like adverbs)
    
    Returns:
        TAGGrammar: English-like grammar for demonstration
    """
    grammar = TAGGrammar(distinguished_symbol="sentence")
    
    # Tree 1: Action modification (auxiliary)
    # Original: a -> o* a R o*  
    # English: action -> adverb* action sentence adverb*
    tree1 = ElementaryTree.auxiliary("action")
    tree1.add_adjunction_node("adverb", optional=True)
    tree1.add_foot_node("action") 
    tree1.add_substitution_node("sentence")
    tree1.add_adjunction_node("adverb", optional=True)
    grammar.add_tree(tree1, tree_id=1, description="Action with sentence embedding")
    
    # Tree 2: Sentence modification (auxiliary)
    # Original: R -> o* R*
    # English: sentence -> adverb* sentence*  
    tree2 = ElementaryTree.auxiliary("sentence")
    tree2.add_adjunction_node("adverb", optional=True)
    tree2.add_foot_node("sentence")
    grammar.add_tree(tree2, tree_id=2, description="Adverbial sentence modification")
    
    # Tree 3: Optional modifier with reading
    # Original: o -> o* a "r" a*
    # English: adverb -> adverb* action "reads" action*
    tree3 = ElementaryTree.auxiliary("adverb")
    tree3.add_adjunction_node("adverb", optional=True) 
    tree3.add_foot_node("adverb")  # Foot must match root
    tree3.add_terminal("reads")
    tree3.add_adjunction_node("action") 
    grammar.add_tree(tree3, tree_id=3, description="Adverb with reading action")
    
    # Tree 4: Main sentence structure (initial)
    # Original: R -> a o* "r" o* "s" a
    # English: sentence -> action adverb* "book" adverb* "student" action
    tree4 = ElementaryTree.initial("sentence") 
    tree4.add_adjunction_node("action")
    tree4.add_adjunction_node("adverb", optional=True)
    tree4.add_terminal("book") 
    tree4.add_adjunction_node("adverb", optional=True)
    tree4.add_terminal("student")
    tree4.add_adjunction_node("action")
    grammar.add_tree(tree4, tree_id=4, description="Basic sentence: action book student action")
    
    # Tree 5: Simple sentence (initial) 
    # Original: R -> "r" "s"
    # English: sentence -> "book" "student" 
    tree5 = ElementaryTree.initial("sentence")
    tree5.add_terminal("book")
    tree5.add_terminal("student") 
    grammar.add_tree(tree5, tree_id=5, description="Simple: book student")
    
    # Tree 6: Action with reading (auxiliary)
    # Original: a -> "r" a a* a
    # English: action -> "book" action action* action
    tree6 = ElementaryTree.auxiliary("action")
    tree6.add_terminal("book")
    tree6.add_adjunction_node("action")
    tree6.add_foot_node("action")
    tree6.add_adjunction_node("action") 
    grammar.add_tree(tree6, tree_id=6, description="Action: book action action* action")
    
    # Tree 7: Action with subject (auxiliary)
    # Original: a -> a* a "s" a
    # English: action -> action* action "student" action
    tree7 = ElementaryTree.auxiliary("action")
    tree7.add_foot_node("action")
    tree7.add_adjunction_node("action") 
    tree7.add_terminal("student")
    tree7.add_adjunction_node("action")
    grammar.add_tree(tree7, tree_id=7, description="Action: action* action student action")
    
    # Tree 8: Simple action with subject (auxiliary)
    # Original: a -> "s" a*
    # English: action -> "student" action*
    tree8 = ElementaryTree.auxiliary("action") 
    tree8.add_terminal("student")
    tree8.add_foot_node("action")
    grammar.add_tree(tree8, tree_id=8, description="Simple action: student action*")
    
    # Tree 9: Complex action structure (auxiliary)
    # Original: a -> o* a* o* a R a
    # English: action -> adverb* action* adverb* action sentence action
    tree9 = ElementaryTree.auxiliary("action")
    tree9.add_adjunction_node("adverb", optional=True)
    tree9.add_foot_node("action")
    tree9.add_adjunction_node("adverb", optional=True) 
    tree9.add_adjunction_node("action")
    tree9.add_substitution_node("sentence")
    tree9.add_adjunction_node("action")
    grammar.add_tree(tree9, tree_id=9, description="Complex: adverb* action* adverb* action sentence action")
    
    # Tree 10: Action with reading and modifiers (auxiliary)
    # Original: a -> a o* "r" a* o*
    # English: action -> action adverb* "book" action* adverb* 
    tree10 = ElementaryTree.auxiliary("action")
    tree10.add_adjunction_node("action")
    tree10.add_adjunction_node("adverb", optional=True)
    tree10.add_terminal("book")
    tree10.add_foot_node("action")
    tree10.add_adjunction_node("adverb", optional=True)
    grammar.add_tree(tree10, tree_id=10, description="Action: action adverb* book action* adverb*")
    
    return grammar


def get_english_test_cases() -> List[Tuple[List[str], str, str]]:
    """
    Returns English test cases with their abstract equivalents.
    
    Returns:
        List of (tokens, abstract_equivalent, description) tuples
    """
    return [
        # Main example from paper
        (
            ["book", "book", "book", "student", "student", "student", "book", "student"],
            "rrrsssrs", 
            "Complex sentence with multiple books and students"
        ),
        
        # Simple cases
        (
            ["book", "student"], 
            "rs",
            "Simple sentence: book student"
        ),
        
        (
            ["book", "book", "student"],
            "rrs", 
            "Book book student - with one modification"
        ),
        
        (
            ["book", "book", "book", "student"],
            "rrrs",
            "Multiple books with student"
        ),
        
        # Different patterns
        (
            ["student", "book", "student"], 
            "srs",
            "Student book student pattern"
        ),
        
        (
            ["book", "student", "student"],
            "rss",
            "Book with multiple students"
        ),
    ]


def get_readable_grammar_description() -> Dict[str, str]:
    """
    Returns readable descriptions of grammar components.
    
    Returns:
        Dictionary mapping grammar elements to descriptions
    """
    return {
        "sentence": "Complete grammatical sentence (root symbol)",
        "action": "Action or verb phrase that can be modified",
        "adverb": "Optional modifier (adverb, adjective, etc.)",
        "book": "Terminal representing reading/object concepts", 
        "student": "Terminal representing subject/agent concepts",
        "reads": "Specific reading action terminal",
        
        # Tree descriptions
        "tree_1": "Embeds a sentence within an action phrase",
        "tree_2": "Adds optional adverbial modification to sentences", 
        "tree_3": "Creates adverb that includes reading action",
        "tree_4": "Basic sentence template with subject and object slots",
        "tree_5": "Minimal sentence: just object and subject",
        "tree_6": "Complex action involving multiple action components",
        "tree_7": "Action that places subject in the middle",
        "tree_8": "Simple action starting with subject",
        "tree_9": "Most complex pattern with embedded sentence",
        "tree_10": "Action with book and optional modifiers",
    }


def create_intuitive_examples() -> List[Tuple[str, List[str], str]]:
    """
    Creates more intuitive English examples for teaching.
    
    Returns:
        List of (natural_english, tokens, explanation) tuples
    """
    return [
        (
            "The student reads",
            ["student", "reads"],
            "Basic subject-verb structure using simple terminals"
        ),
        
        (
            "The student quickly reads books", 
            ["student", "quickly", "reads", "book"],
            "Subject with adverbial modification and object"
        ),
        
        (
            "The student always carefully reads many books",
            ["student", "always", "carefully", "reads", "book", "book"],
            "Complex sentence with multiple modifiers and objects"
        ),
        
        (
            "Students read books students read",
            ["student", "book", "student", "book"], 
            "Recursive structure showing TAG's power for complex patterns"
        ),
    ]


def map_abstract_to_english(abstract_tokens: List[str]) -> List[str]:
    """
    Maps abstract tokens from paper to English equivalents.
    
    Args:
        abstract_tokens: List of abstract tokens ("r", "s", etc.)
        
    Returns:
        List of corresponding English tokens
    """
    mapping = {
        "r": "book",
        "s": "student", 
        "R": "sentence",
        "a": "action",
        "o": "adverb"
    }
    
    return [mapping.get(token, token) for token in abstract_tokens]


def map_english_to_abstract(english_tokens: List[str]) -> List[str]:
    """
    Maps English tokens back to abstract equivalents.
    
    Args:
        english_tokens: List of English tokens
        
    Returns:
        List of corresponding abstract tokens
    """
    reverse_mapping = {
        "book": "r",
        "reads": "r", 
        "student": "s",
        "quickly": "s",
        "always": "s", 
        "sentence": "R",
        "action": "a",
        "adverb": "o"
    }
    
    return [reverse_mapping.get(token, token) for token in english_tokens]


# Example usage and validation
if __name__ == "__main__":
    # Create English grammar
    grammar = create_english_mini_grammar()
    print(f"Created English-like grammar with {len(grammar.trees)} elementary trees")
    
    # Show test cases
    test_cases = get_english_test_cases()
    print(f"\nEnglish test cases:")
    for i, (tokens, abstract, description) in enumerate(test_cases, 1):
        print(f"  {i}. {' '.join(tokens)} (={abstract}) - {description}")
    
    # Show intuitive examples  
    examples = create_intuitive_examples()
    print(f"\nIntuitive examples:")
    for natural, tokens, explanation in examples:
        print(f"  '{natural}' -> {tokens}")
        print(f"    {explanation}")
        print()
    
    # Show grammar descriptions
    descriptions = get_readable_grammar_description()
    print("Grammar element descriptions:")
    for element in ["sentence", "action", "book", "student"]:
        print(f"  {element}: {descriptions[element]}")