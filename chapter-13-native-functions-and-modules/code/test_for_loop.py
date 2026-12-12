import unittest

import evaluator
from parser import parse
from tokenizer import tokenize

class ForLoopTests(unittest.TestCase):
    def run_source(self, source, environment=None):
        if environment is None:
            environment = {}

        result, environment = evaluator.evaluate_source(
            source, environment
        )
        return result, environment

    # Basic for loop should run the initializer, condition, body, and update in the correct order
    def test_basic_for_loop(self):
        result, environment = evaluate_source('i=0; total=0; for (i=0; i<10; i=i+1) { total=total+i }')
        assert result == (None, None)
        assert environment["i"] == 10
        assert environment["total"] == 45

    # A false initial contition means body never runs
    def test_zero_iterations(self):
        result, environment = evaluate_source('i=0; for (i=0; false; i=i+1) { i=99 }')
        assert result == (None, None)
        assert environment["i"] == 0

    def test_condition_requires_boolean(self):

    # break stops the loop and completes normally
    def test_break_stops_loop(self):
        result, environment = evaluate_source('i=0; for (i=0; i<10; i=i+1) { if (i==3) { break } }')
        assert result == (None, None)
        assert environment["i"] == 3

    # conitinue must still execute the update
    def test_continue_executes_update(self):
        result, environment = evaluate_source(
            'steps=0; i=0; '
            'for (i=0; steps<5; i=i+1) { '
            'steps=steps+1; '
            'if (steps == 3) { if(true) { continue } } '
            '}'
        )
        assert result == (None, None)
        assert environment["steps"] == 5
        assert environment["i"] == 5

    # break in an inner loop shouldnt stop the outer loop
    def test_nested_loop_inner_break(self):
        result, environment = evaluate_source(
            'total=0; '
            'for (i=0; i<3; i=i+1) { '
            'for (j=0; j<5; j=j+1) { '
            'if (j==2) { break }; '
            'total=total+1 '
            '} '
            '}'
        )
        assert result == (None, None)
        assert environment["i"] == 3
        assert environment["j"] == 2
        assert environment["total"] == 6

    # return must leave the loop without executing the update
    def test_return_exits_loop_without_update(self):
        result, environment = evaluate_source(
            'function first() { '
            'for (i=0; i<5; i=missing) { return i }; '
            'return -1 '
            '}; '
            'answer=first()'
        )
        assert result == (None, None)
        assert environment["answer"] == 0

    # exit must propagate out of the loop without executing the update
    def test_exit_propagates_without_updates(self):
        result, environment = evaluate_source('for (i=0; i<5; i=missing) { exit(7) }')
        assert result == (7, "exit")

    def test_missing_initializer_rejected(self):

    def test_missing_condition_rejected(self):

    def test_missing_update_rejected(self):

    def test_umbraced_body_rejected(self):



if __name__ == '__main__':
    unittest.main()