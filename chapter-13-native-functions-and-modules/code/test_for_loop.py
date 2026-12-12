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
        result, env = self.run_source(
        'i=0; total=0; '
        'for (i=0; i<10; i=i+1) { '
        'total=total+i '
        '}'
        )
        self.assertEqual(result, (None, None))
        self.assertEqual(env['i'], 10)
        self.assertEqual(env['total'], 45)

    # A false initial contition means body never runs
    def test_zero_iterations(self):
        result, env = self.run_source(
            'i=0; '
            'for (i=0; false; i=i+1) { i=99 }'
        )
        self.assertEqual(result, (None, None))
        self.assertEqual(env['i'], 0)

    def test_condition_requires_boolean(self):
        while self.assertRaises(TypeError):
            self.run_source(
                'for (i=0; 1; i=i+1) { i=i+1 }'
            )

    # break stops the loop and completes normally
    def test_break_stops_loop(self):
        result, env = self.run_source(
            'for (i=0; i<10; i=i+1) { '
            'if (i==3) { break} '
            '}'
        )
        self.assertEqual(result, (None, None))
        self.assertEqual(env['i'], 3)

    # conitinue must still execute the update
    def test_continue_executes_update(self):
        result, env = self.run_source(
            'steps=0; i=0; '
            'for (i=0; steps<5; i=i+1) { '
            'steps=steps+1; '
            'if (steps == 3) { if(true) { continue } '
            '} '
            '}'
        )
        self.assertEqual(result, (None, None))
        self.assertEqual(env['steps'], 5)
        self.assertEqual(env['i'], 5)

    # break in an inner loop shouldnt stop the outer loop
    def test_nested_loop_inner_break(self):
        result, env = self.run_source(
            'total=0; '
            'for (i=0; i<3; i=i+1) { '
            'for (j=0; j<5; j=j+1) { '
            'if (j==2) { break }; '
            'total=total+1 '
            '} '
            '}'
        )
        self.assertEqual(result, (None, None))
        self.assertEqual(env['i'], 3)
        self.assertEqual(env['j'], 2)
        self.assertEqual(env['total'], 6)

    # return must leave the loop without executing the update
    def test_return_exits_loop_without_update(self):
        result, env = self.run_source(
            'function first() { '
            'for (i=0; i<5; i=missing) { return i }; '
            'return -1 '
            '}; '
            'answer=first()'
        )
        self.assertEqual(result, (None, None))
        self.assertEqual(env['answer'], 0)


    # exit must propagate out of the loop without executing the update
    def test_exit_propagates_without_updates(self):
        result, env = self.run_source(
            'for (i=0; i<5; i=missing) { exit(7) }'
        )
        self.assertEqual(result, (7, 'exit'))

    def test_missing_initializer_rejected(self):
        with self.assertRaises(SyntaxError):
            parse(tokenize(
                'for (; true; i=i+1) { i=i+1 }'
            ))

    def test_missing_condition_rejected(self):
        with self.assertRaises(SyntaxError):
            parse(tokenize(
                'for (i=0; ; i=i+1) { i=i+1 }'
            ))

    def test_missing_update_rejected(self):
        with self.assertRaises(SyntaxError):
            parse(tokenize(
                'for (i=0; true; ) { i=i+1 }'
            ))

    def test_umbraced_body_rejected(self):
        with self.assertRaises(SyntaxError):
            parse(tokenize(
                'for (i=0; i<5; i=i+1) i=i+1'
            ))



if __name__ == '__main__':
    unittest.main()