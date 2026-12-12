#FINAL PROJECT: negative indexing

#A negative index counts back from the end of a list or string
# -1 is the last element and -length is the first. 
#Anything below -length is out of range. 
#Reading lists and strings and assigning into lists all follow this rule, 
#because both paths go through require_index in evaluator.py. 
#Slice bounds go through require_slice_bound and are unchanged.
#Run with:  python3 -m unittest test_negative_indexing -v

import unittest

import evaluator


class NegativeIndexingTests(unittest.TestCase):
    def run_source(self, source, environment=None):
        if environment is None:
            environment = {}
        result, environment = evaluator.evaluate_source(source, environment)
        return result, environment

    #Reading a list
    def test_minus_one_is_the_last_element(self):
        _, env = self.run_source('a=[10, 20, 30]; x=a[-1]')
        self.assertEqual(env["x"], 30)

    def test_minus_two_is_the_second_to_last_element(self):
        _, env = self.run_source('a=[10, 20, 30]; x=a[-2]')
        self.assertEqual(env["x"], 20)

    def test_minus_length_is_the_first_element(self):
        _, env = self.run_source('a=[10, 20, 30]; x=a[-3]')
        self.assertEqual(env["x"], 10)

    def test_every_negative_index_matches_its_positive_partner(self):
        # a[-k] and a[length(a) - k] name the same element for every k.
        for k in range(1, 6):
            with self.subTest(k=k):
                _, env = self.run_source(
                    f'a=[1, 2, 3, 4, 5]; x=a[-{k}]; y=a[length(a) - {k}]')
                self.assertEqual(env["x"], env["y"])

    def test_one_element_list(self):
        _, env = self.run_source('a=[7]; x=a[-1]')
        self.assertEqual(env["x"], 7)

    def test_index_can_come_from_a_variable_or_expression(self):
        _, env = self.run_source('a=[1, 2, 3]; i=-1; x=a[i]; y=a[0 - 2]')
        self.assertEqual(env["x"], 3)
        self.assertEqual(env["y"], 2)

    def test_whole_number_float_is_accepted(self):
        # Same rule as nonnegative indexes
        _, env = self.run_source('a=[1, 2, 3]; x=a[-1.0]')
        self.assertEqual(env["x"], 3)

    def test_nested_lists(self):
        _, env = self.run_source('m=[[1, 2], [3, 4]]; x=m[-1][-1]; y=m[-2][0]')
        self.assertEqual(env["x"], 4)
        self.assertEqual(env["y"], 1)

    def test_list_literal_can_be_indexed_directly(self):
        _, env = self.run_source('x=[5, 6, 7][-1]')
        self.assertEqual(env["x"], 7)

    #Reading a string
    def test_string_minus_one_is_the_last_character(self):
        _, env = self.run_source('x="hello"[-1]')
        self.assertEqual(env["x"], "o")

    def test_string_minus_length_is_the_first_character(self):
        _, env = self.run_source('s="hello"; x=s[-5]')
        self.assertEqual(env["x"], "h")

    #Writing into a list
    def test_assign_to_the_last_element(self):
        _, env = self.run_source('a=[1, 2, 3]; a[-1]=99')
        self.assertEqual(env["a"], [1, 2, 99])

    def test_assign_to_the_first_element_with_minus_length(self):
        _, env = self.run_source('a=[1, 2, 3]; a[-3]=0')
        self.assertEqual(env["a"], [0, 2, 3])

    def test_write_then_read_back(self):
        _, env = self.run_source('a=[1, 2, 3]; a[-2]=7; x=a[1]; y=a[-2]')
        self.assertEqual(env["x"], 7)
        self.assertEqual(env["y"], 7)

    def test_assignment_evaluates_to_the_assigned_value(self):
        _, env = self.run_source('a=[1, 2, 3]; x=(a[-1]=5)')
        self.assertEqual(env["x"], 5)

    def test_write_is_seen_through_an_alias(self):
        _, env = self.run_source('a=[1, 2, 3]; b=a; a[-1]=42')
        self.assertEqual(env["b"], [1, 2, 42])

    def test_nested_write(self):
        _, env = self.run_source('m=[[1, 2], [3, 4]]; m[-1][-1]=0')
        self.assertEqual(env["m"], [[1, 2], [3, 0]])

    #Out of range rejected
    def test_one_past_the_front_rejected(self):
        with self.assertRaises(IndexError):
            self.run_source('a=[1, 2, 3]; x=a[-4]')

    def test_far_too_negative_rejected(self):
        with self.assertRaises(IndexError):
            self.run_source('a=[1, 2, 3]; x=a[-100]')

    def test_empty_list_rejected(self):
        with self.assertRaises(IndexError):
            self.run_source('a=[]; x=a[-1]')

    def test_empty_string_rejected(self):
        with self.assertRaises(IndexError):
            self.run_source('x=""[-1]')

    def test_too_negative_string_index_rejected(self):
        with self.assertRaises(IndexError):
            self.run_source('x="hello"[-6]')

    def test_too_negative_write_rejected_and_list_unchanged(self):
        environment = {}
        with self.assertRaises(IndexError):
            self.run_source('a=[1, 2, 3]; a[-4]=0', environment)
        self.assertEqual(environment["a"], [1, 2, 3])

    def test_write_into_empty_list_rejected(self):
        with self.assertRaises(IndexError):
            self.run_source('a=[]; a[-1]=0')

    #Other existing rules still hold
    def test_fractional_negative_index_rejected(self):
        with self.assertRaises(TypeError):
            self.run_source('a=[1, 2, 3]; x=a[-1.5]')

    def test_negating_a_boolean_index_rejected(self):
        with self.assertRaises(TypeError):
            self.run_source('a=[1, 2, 3]; x=a[-true]')

    def test_string_still_cannot_be_assigned_into(self):
        with self.assertRaises(TypeError):
            self.run_source('s="abc"; s[-1]="z"')

    def test_object_keys_are_not_affected(self):
        with self.assertRaises(TypeError):
            self.run_source('o={"a": 1}; x=o[-1]')

    def test_slice_bounds_stay_nonnegative(self):
        # Design choice: only indexing gains negative values; slice() keeps its existing bounds rules.
        with self.assertRaises(IndexError):
            self.run_source('x=slice([1, 2, 3], -1, 3)')

    #Evaluation order: the index is evaluated once
    def test_side_effecting_index_runs_once_when_reading(self):
        _, env = self.run_source('''
            calls = 0;
            function last() { set calls = calls + 1; return -1 };
            a = [1, 2, 3];
            x = a[last()];
        ''')
        self.assertEqual(env["x"], 3)
        self.assertEqual(env["calls"], 1)

    def test_side_effecting_index_runs_once_when_writing(self):
        _, env = self.run_source('''
            calls = 0;
            function last() { set calls = calls + 1; return -1 };
            a = [1, 2, 3];
            a[last()] = 9;
        ''')
        self.assertEqual(env["a"], [1, 2, 9])
        self.assertEqual(env["calls"], 1)

    #An entire program
    def test_walk_a_list_backward_with_a_loop(self):
        _, env = self.run_source('''
            a = [1, 2, 3];
            i = -1;
            total = 0;
            while (i >= 0 - length(a)) { total = total * 10 + a[i]; i = i - 1 };
        ''')
        self.assertEqual(env["total"], 321)


if __name__ == "__main__":
    unittest.main()