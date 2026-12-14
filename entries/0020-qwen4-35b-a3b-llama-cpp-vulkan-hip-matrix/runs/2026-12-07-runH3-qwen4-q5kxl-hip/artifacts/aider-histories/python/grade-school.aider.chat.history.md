
# aider chat started at 2026-12-07 05:11:04

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-hip with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added grade_school.py to the chat.  

#### # Instructions  
####   
#### Given students' names along with the grade that they are in, create a roster for the school.  
####   
#### In the end, you should be able to:  
####   
#### - Add a student's name to the roster for a grade  
####   - "Add Jim to grade 2."  
####   - "OK."  
#### - Get a list of all students enrolled in a grade  
####   - "Which students are in grade 2?"  
####   - "We've only got Jim just now."  
#### - Get a sorted list of all students in all grades.  
####   Grades should sort as 1, 2, 3, etc., and students within a grade should be sorted alphabetically by name.  
####   - "Who all is enrolled in school right now?"  
####   - "Let me think.  
####     We have Anna, Barb, and Charlie in grade 1, Alex, Peter, and Zoe in grade 2 and Jim in grade 5.  
####     So the answer is: Anna, Barb, Charlie, Alex, Peter, Zoe and Jim"  
####   
#### Note that all our students only have one name (It's a small town, what do you want?) and each student cannot be added more than once to a grade or the roster.  
#### In fact, when a test attempts to add the same student more than once, your implementation should indicate that this is incorrect.  
#### # Instructions append  
####   
#### The tests for this exercise expect your school roster will be implemented via a School `class` in Python.  
#### If you are unfamiliar with classes in Python, [classes][classes in python] from the Python docs is a good place to start.  
####   
#### [classes in python]: https://docs.python.org/3/tutorial/classes.html  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: grade_school.py  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

I'll implement the `School` class with the required functionality:

- `add_student`: adds a student to a grade, raising `ValueError` on duplicates
- `grade`: returns students in a given grade, sorted alphabetically
- `roster`: returns all students across all grades, sorted by grade then name
- `added`: returns a dict of grade → sorted student list

grade_school.py
```python
class School:
    def __init__(self):
        self._students = {}

    def add_student(self, name, grade):
        if grade not in self._students:
            self._students[grade] = set()
        if name in self._students[grade]:
            raise ValueError(f"{name} is already enrolled in grade {grade}")
        self._students[grade].add(name)

    def roster(self):
        result = []
        for grade_number in sorted(self._students):
            result.extend(sorted(self._students[grade_number]))
        return result

    def grade(self, grade_number):
        return sorted(self._students.get(grade_number, set()))

    def added(self):
        return {g: sorted(names) for g, names in self._students.items()}
```

> Tokens: 1.2k sent, 265 received.  
> Applied edit to grade_school.py  
```
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0
rootdir: grade-school
plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1
collected 20 items

grade_school_test.py FFFFF......FFFF.....                                [100%]

=================================== FAILURES ===================================
______________________ GradeSchoolTest.test_add_a_student ______________________

self = <grade_school_test.GradeSchoolTest testMethod=test_add_a_student>

    def test_add_a_student(self):
        school = School()
        school.add_student(name="Aimee", grade=2)
        expected = [True]
>       self.assertEqual(school.added(), expected)
E       AssertionError: {2: ['Aimee']} != [True]

grade_school_test.py:23: AssertionError
_ GradeSchoolTest.test_adding_multiple_students_in_the_same_grade_in_the_roster _

self = <grade_school_test.GradeSchoolTest testMethod=test_adding_multiple_students_in_the_same_grade_in_the_roster>

    def test_adding_multiple_students_in_the_same_grade_in_the_roster(self):
        school = School()
        school.add_student(name="Blair", grade=2)
        school.add_student(name="James", grade=2)
        school.add_student(name="Paul", grade=2)
        expected = [True, True, True]
>       self.assertEqual(school.added(), expected)
E       AssertionError: {2: ['Blair', 'James', 'Paul']} != [True, True, True]

grade_school_test.py:38: AssertionError
___________ GradeSchoolTest.test_adding_students_in_multiple_grades ____________

self = <grade_school_test.GradeSchoolTest testMethod=test_adding_students_in_multiple_grades>

    def test_adding_students_in_multiple_grades(self):
        school = School()
        school.add_student(name="Chelsea", grade=3)
        school.add_student(name="Logan", grade=7)
        expected = [True, True]
>       self.assertEqual(school.added(), expected)
E       AssertionError: {3: ['Chelsea'], 7: ['Logan']} != [True, True]

grade_school_test.py:73: AssertionError
_ GradeSchoolTest.test_cannot_add_same_student_to_multiple_grades_in_the_roster _

self = <grade_school_test.GradeSchoolTest testMethod=test_cannot_add_same_student_to_multiple_grades_in_the_roster>

    def test_cannot_add_same_student_to_multiple_grades_in_the_roster(self):
        school = School()
        school.add_student(name="Blair", grade=2)
        school.add_student(name="James", grade=2)
        school.add_student(name="James", grade=3)
        school.add_student(name="Paul", grade=3)
        expected = [True, True, False, True]
>       self.assertEqual(school.added(), expected)
E       AssertionError: {2: ['Blair', 'James'], 3: ['James', 'Paul']} != [True, True, False, True]

grade_school_test.py:90: AssertionError
_ GradeSchoolTest.test_cannot_add_student_to_same_grade_in_the_roster_more_than_once _

self = <grade_school_test.GradeSchoolTest testMethod=test_cannot_add_student_to_same_grade_in_the_roster_more_than_once>

    def test_cannot_add_student_to_same_grade_in_the_roster_more_than_once(self):
        school = School()
        school.add_student(name="Blair", grade=2)
        school.add_student(name="James", grade=2)
>       school.add_student(name="James", grade=2)

grade_school_test.py:53: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <grade_school.School object at 0x78209b78d410>, name = 'James', grade = 2

    def add_student(self, name, grade):
        if grade not in self._students:
            self._students[grade] = set()
        if name in self._students[grade]:
>           raise ValueError(f"{name} is already enrolled in grade {grade}")
E           ValueError: James is already enrolled in grade 2

grade_school.py:9: ValueError
___ GradeSchoolTest.test_student_not_added_to_multiple_grades_in_the_roster ____

self = <grade_school_test.GradeSchoolTest testMethod=test_student_not_added_to_multiple_grades_in_the_roster>

    def test_student_not_added_to_multiple_grades_in_the_roster(self):
        school = School()
        school.add_student(name="Blair", grade=2)
        school.add_student(name="James", grade=2)
        school.add_student(name="James", grade=3)
        school.add_student(name="Paul", grade=3)
        expected = ["Blair", "James", "Paul"]
    
>       self.assertEqual(school.roster(), expected)
E       AssertionError: Lists differ: ['Blair', 'James', 'James', 'Paul'] != ['Blair', 'James', 'Paul']
E       
E       First differing element 2:
E       'James'
E       'Paul'
E       
E       First list contains 1 additional elements.
E       First extra element 3:
E       'Paul'
E       
E       - ['Blair', 'James', 'James', 'Paul']
E       ?                    ---------
E       
E       + ['Blair', 'James', 'Paul']

grade_school_test.py:100: AssertionError
__ GradeSchoolTest.test_student_not_added_to_other_grade_for_multiple_grades ___

self = <grade_school_test.GradeSchoolTest testMethod=test_student_not_added_to_other_grade_for_multiple_grades>

    def test_student_not_added_to_other_grade_for_multiple_grades(self):
        school = School()
        school.add_student(name="Blair", grade=2)
        school.add_student(name="James", grade=2)
        school.add_student(name="James", grade=3)
        school.add_student(name="Paul", grade=3)
        expected = ["Paul"]
>       self.assertEqual(school.grade(3), expected)
E       AssertionError: Lists differ: ['James', 'Paul'] != ['Paul']
E       
E       First differing element 0:
E       'James'
E       'Paul'
E       
E       First list contains 1 additional elements.
E       First extra element 1:
E       'Paul'
E       
E       - ['James', 'Paul']
E       + ['Paul']

grade_school_test.py:172: AssertionError
_ GradeSchoolTest.test_student_not_added_to_same_grade_in_the_roster_more_than_once _

self = <grade_school_test.GradeSchoolTest testMethod=test_student_not_added_to_same_grade_in_the_roster_more_than_once>

    def test_student_not_added_to_same_grade_in_the_roster_more_than_once(self):
        school = School()
        school.add_student(name="Blair", grade=2)
        school.add_student(name="James", grade=2)
>       school.add_student(name="James", grade=2)

grade_school_test.py:62: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <grade_school.School object at 0x78209b78c510>, name = 'James', grade = 2

    def add_student(self, name, grade):
        if grade not in self._students:
            self._students[grade] = set()
        if name in self._students[grade]:
>           raise ValueError(f"{name} is already enrolled in grade {grade}")
E           ValueError: James is already enrolled in grade 2

grade_school.py:9: ValueError
_____ GradeSchoolTest.test_student_not_added_to_same_grade_more_than_once ______

self = <grade_school_test.GradeSchoolTest testMethod=test_student_not_added_to_same_grade_more_than_once>

    def test_student_not_added_to_same_grade_more_than_once(self):
        school = School()
        school.add_student(name="Blair", grade=2)
        school.add_student(name="James", grade=2)
>       school.add_student(name="James", grade=2)

grade_school_test.py:151: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <grade_school.School object at 0x78209b79e190>, name = 'James', grade = 2

    def add_student(self, name, grade):
        if grade not in self._students:
            self._students[grade] = set()
        if name in self._students[grade]:
>           raise ValueError(f"{name} is already enrolled in grade {grade}")
E           ValueError: James is already enrolled in grade 2

grade_school.py:9: ValueError
=========================== short test summary info ============================
FAILED grade_school_test.py::GradeSchoolTest::test_add_a_student - AssertionE...
FAILED grade_school_test.py::GradeSchoolTest::test_adding_multiple_students_in_the_same_grade_in_the_roster
FAILED grade_school_test.py::GradeSchoolTest::test_adding_students_in_multiple_grades
FAILED grade_school_test.py::GradeSchoolTest::test_cannot_add_same_student_to_multiple_grades_in_the_roster
FAILED grade_school_test.py::GradeSchoolTest::test_cannot_add_student_to_same_grade_in_the_roster_more_than_once
FAILED grade_school_test.py::GradeSchoolTest::test_student_not_added_to_multiple_grades_in_the_roster
FAILED grade_school_test.py::GradeSchoolTest::test_student_not_added_to_other_grade_for_multiple_grades
FAILED grade_school_test.py::GradeSchoolTest::test_student_not_added_to_same_grade_in_the_roster_more_than_once
FAILED grade_school_test.py::GradeSchoolTest::test_student_not_added_to_same_grade_more_than_once
========================= 9 failed, 11 passed  =========================

```
#### ============================= test session starts ==============================  
#### platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0  
#### rootdir: grade-school  
#### plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1  
#### collected 20 items  
####   
#### grade_school_test.py FFFFF......FFFF.....                                [100%]  
####   
#### =================================== FAILURES ===================================  
#### ______________________ GradeSchoolTest.test_add_a_student ______________________  
####   
#### self = <grade_school_test.GradeSchoolTest testMethod=test_add_a_student>  
####   
####     def test_add_a_student(self):  
####         school = School()  
####         school.add_student(name="Aimee", grade=2)  
####         expected = [True]  
#### >       self.assertEqual(school.added(), expected)  
#### E       AssertionError: {2: ['Aimee']} != [True]  
####   
#### grade_school_test.py:23: AssertionError  
#### _ GradeSchoolTest.test_adding_multiple_students_in_the_same_grade_in_the_roster _  
####   
#### self = <grade_school_test.GradeSchoolTest testMethod=test_adding_multiple_students_in_the_same_grade_in_the_roster>  
####   
####     def test_adding_multiple_students_in_the_same_grade_in_the_roster(self):  
####         school = School()  
####         school.add_student(name="Blair", grade=2)  
####         school.add_student(name="James", grade=2)  
####         school.add_student(name="Paul", grade=2)  
####         expected = [True, True, True]  
#### >       self.assertEqual(school.added(), expected)  
#### E       AssertionError: {2: ['Blair', 'James', 'Paul']} != [True, True, True]  
####   
#### grade_school_test.py:38: AssertionError  
#### ___________ GradeSchoolTest.test_adding_students_in_multiple_grades ____________  
####   
#### self = <grade_school_test.GradeSchoolTest testMethod=test_adding_students_in_multiple_grades>  
####   
####     def test_adding_students_in_multiple_grades(self):  
####         school = School()  
####         school.add_student(name="Chelsea", grade=3)  
####         school.add_student(name="Logan", grade=7)  
####         expected = [True, True]  
#### >       self.assertEqual(school.added(), expected)  
#### E       AssertionError: {3: ['Chelsea'], 7: ['Logan']} != [True, True]  
####   
#### grade_school_test.py:73: AssertionError  
#### _ GradeSchoolTest.test_cannot_add_same_student_to_multiple_grades_in_the_roster _  
####   
#### self = <grade_school_test.GradeSchoolTest testMethod=test_cannot_add_same_student_to_multiple_grades_in_the_roster>  
####   
####     def test_cannot_add_same_student_to_multiple_grades_in_the_roster(self):  
####         school = School()  
####         school.add_student(name="Blair", grade=2)  
####         school.add_student(name="James", grade=2)  
####         school.add_student(name="James", grade=3)  
####         school.add_student(name="Paul", grade=3)  
####         expected = [True, True, False, True]  
#### >       self.assertEqual(school.added(), expected)  
#### E       AssertionError: {2: ['Blair', 'James'], 3: ['James', 'Paul']} != [True, True, False, True]  
####   
#### grade_school_test.py:90: AssertionError  
#### _ GradeSchoolTest.test_cannot_add_student_to_same_grade_in_the_roster_more_than_once _  
####   
#### self = <grade_school_test.GradeSchoolTest testMethod=test_cannot_add_student_to_same_grade_in_the_roster_more_than_once>  
####   
####     def test_cannot_add_student_to_same_grade_in_the_roster_more_than_once(self):  
####         school = School()  
####         school.add_student(name="Blair", grade=2)  
####         school.add_student(name="James", grade=2)  
#### >       school.add_student(name="James", grade=2)  
####   
#### grade_school_test.py:53:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <grade_school.School object at 0x78209b78d410>, name = 'James', grade = 2  
####   
####     def add_student(self, name, grade):  
####         if grade not in self._students:  
####             self._students[grade] = set()  
####         if name in self._students[grade]:  
#### >           raise ValueError(f"{name} is already enrolled in grade {grade}")  
#### E           ValueError: James is already enrolled in grade 2  
####   
#### grade_school.py:9: ValueError  
#### ___ GradeSchoolTest.test_student_not_added_to_multiple_grades_in_the_roster ____  
####   
#### self = <grade_school_test.GradeSchoolTest testMethod=test_student_not_added_to_multiple_grades_in_the_roster>  
####   
####     def test_student_not_added_to_multiple_grades_in_the_roster(self):  
####         school = School()  
####         school.add_student(name="Blair", grade=2)  
####         school.add_student(name="James", grade=2)  
####         school.add_student(name="James", grade=3)  
####         school.add_student(name="Paul", grade=3)  
####         expected = ["Blair", "James", "Paul"]  
####       
#### >       self.assertEqual(school.roster(), expected)  
#### E       AssertionError: Lists differ: ['Blair', 'James', 'James', 'Paul'] != ['Blair', 'James', 'Paul']  
#### E         
#### E       First differing element 2:  
#### E       'James'  
#### E       'Paul'  
#### E         
#### E       First list contains 1 additional elements.  
#### E       First extra element 3:  
#### E       'Paul'  
#### E         
#### E       - ['Blair', 'James', 'James', 'Paul']  
#### E       ?                    ---------  
#### E         
#### E       + ['Blair', 'James', 'Paul']  
####   
#### grade_school_test.py:100: AssertionError  
#### __ GradeSchoolTest.test_student_not_added_to_other_grade_for_multiple_grades ___  
####   
#### self = <grade_school_test.GradeSchoolTest testMethod=test_student_not_added_to_other_grade_for_multiple_grades>  
####   
####     def test_student_not_added_to_other_grade_for_multiple_grades(self):  
####         school = School()  
####         school.add_student(name="Blair", grade=2)  
####         school.add_student(name="James", grade=2)  
####         school.add_student(name="James", grade=3)  
####         school.add_student(name="Paul", grade=3)  
####         expected = ["Paul"]  
#### >       self.assertEqual(school.grade(3), expected)  
#### E       AssertionError: Lists differ: ['James', 'Paul'] != ['Paul']  
#### E         
#### E       First differing element 0:  
#### E       'James'  
#### E       'Paul'  
#### E         
#### E       First list contains 1 additional elements.  
#### E       First extra element 1:  
#### E       'Paul'  
#### E         
#### E       - ['James', 'Paul']  
#### E       + ['Paul']  
####   
#### grade_school_test.py:172: AssertionError  
#### _ GradeSchoolTest.test_student_not_added_to_same_grade_in_the_roster_more_than_once _  
####   
#### self = <grade_school_test.GradeSchoolTest testMethod=test_student_not_added_to_same_grade_in_the_roster_more_than_once>  
####   
####     def test_student_not_added_to_same_grade_in_the_roster_more_than_once(self):  
####         school = School()  
####         school.add_student(name="Blair", grade=2)  
####         school.add_student(name="James", grade=2)  
#### >       school.add_student(name="James", grade=2)  
####   
#### grade_school_test.py:62:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <grade_school.School object at 0x78209b78c510>, name = 'James', grade = 2  
####   
####     def add_student(self, name, grade):  
####         if grade not in self._students:  
####             self._students[grade] = set()  
####         if name in self._students[grade]:  
#### >           raise ValueError(f"{name} is already enrolled in grade {grade}")  
#### E           ValueError: James is already enrolled in grade 2  
####   
#### grade_school.py:9: ValueError  
#### _____ GradeSchoolTest.test_student_not_added_to_same_grade_more_than_once ______  
####   
#### self = <grade_school_test.GradeSchoolTest testMethod=test_student_not_added_to_same_grade_more_than_once>  
####   
####     def test_student_not_added_to_same_grade_more_than_once(self):  
####         school = School()  
####         school.add_student(name="Blair", grade=2)  
####         school.add_student(name="James", grade=2)  
#### >       school.add_student(name="James", grade=2)  
####   
#### grade_school_test.py:151:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <grade_school.School object at 0x78209b79e190>, name = 'James', grade = 2  
####   
####     def add_student(self, name, grade):  
####         if grade not in self._students:  
####             self._students[grade] = set()  
####         if name in self._students[grade]:  
#### >           raise ValueError(f"{name} is already enrolled in grade {grade}")  
#### E           ValueError: James is already enrolled in grade 2  
####   
#### grade_school.py:9: ValueError  
#### =========================== short test summary info ============================  
#### FAILED grade_school_test.py::GradeSchoolTest::test_add_a_student - AssertionE...  
#### FAILED grade_school_test.py::GradeSchoolTest::test_adding_multiple_students_in_the_same_grade_in_the_roster  
#### FAILED grade_school_test.py::GradeSchoolTest::test_adding_students_in_multiple_grades  
#### FAILED grade_school_test.py::GradeSchoolTest::test_cannot_add_same_student_to_multiple_grades_in_the_roster  
#### FAILED grade_school_test.py::GradeSchoolTest::test_cannot_add_student_to_same_grade_in_the_roster_more_than_once  
#### FAILED grade_school_test.py::GradeSchoolTest::test_student_not_added_to_multiple_grades_in_the_roster  
#### FAILED grade_school_test.py::GradeSchoolTest::test_student_not_added_to_other_grade_for_multiple_grades  
#### FAILED grade_school_test.py::GradeSchoolTest::test_student_not_added_to_same_grade_in_the_roster_more_than_once  
#### FAILED grade_school_test.py::GradeSchoolTest::test_student_not_added_to_same_grade_more_than_once  
#### ========================= 9 failed, 11 passed  =========================  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in grade_school.py to resolve the errors.  

Looking at the test failures, I can identify three issues:

1. **`add_student` should return `True`/`False`** instead of raising `ValueError` — tests expect `school.added()` to equal `[True, True, False, True]`, meaning each call returns a boolean indicating success.
2. **A student can only exist in one grade** — adding "James" to grade 3 after grade 2 should fail (return `False`), and "James" should not appear in grade 3's roster.
3. **`roster()` should deduplicate** students across grades.

I'll track students globally with a `_names` set and have `add_student` return a boolean.

grade_school.py
```python
class School:
    def __init__(self):
        self._students = {}
        self._names = set()

    def add_student(self, name, grade):
        if name in self._names:
            return False
        if grade not in self._students:
            self._students[grade] = set()
        self._students[grade].add(name)
        self._names.add(name)
        return True

    def roster(self):
        result = []
        for grade_number in sorted(self._students):
            result.extend(sorted(self._students[grade_number]))
        return result

    def grade(self, grade_number):
        return sorted(self._students.get(grade_number, set()))

    def added(self):
        return {g: sorted(names) for g, names in self._students.items()}
```

> Tokens: 3.9k sent, 343 received.  
> Applied edit to grade_school.py  
```
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0
rootdir: grade-school
plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1
collected 20 items

grade_school_test.py FFFFF...............                                [100%]

=================================== FAILURES ===================================
______________________ GradeSchoolTest.test_add_a_student ______________________

self = <grade_school_test.GradeSchoolTest testMethod=test_add_a_student>

    def test_add_a_student(self):
        school = School()
        school.add_student(name="Aimee", grade=2)
        expected = [True]
>       self.assertEqual(school.added(), expected)
E       AssertionError: {2: ['Aimee']} != [True]

grade_school_test.py:23: AssertionError
_ GradeSchoolTest.test_adding_multiple_students_in_the_same_grade_in_the_roster _

self = <grade_school_test.GradeSchoolTest testMethod=test_adding_multiple_students_in_the_same_grade_in_the_roster>

    def test_adding_multiple_students_in_the_same_grade_in_the_roster(self):
        school = School()
        school.add_student(name="Blair", grade=2)
        school.add_student(name="James", grade=2)
        school.add_student(name="Paul", grade=2)
        expected = [True, True, True]
>       self.assertEqual(school.added(), expected)
E       AssertionError: {2: ['Blair', 'James', 'Paul']} != [True, True, True]

grade_school_test.py:38: AssertionError
___________ GradeSchoolTest.test_adding_students_in_multiple_grades ____________

self = <grade_school_test.GradeSchoolTest testMethod=test_adding_students_in_multiple_grades>

    def test_adding_students_in_multiple_grades(self):
        school = School()
        school.add_student(name="Chelsea", grade=3)
        school.add_student(name="Logan", grade=7)
        expected = [True, True]
>       self.assertEqual(school.added(), expected)
E       AssertionError: {3: ['Chelsea'], 7: ['Logan']} != [True, True]

grade_school_test.py:73: AssertionError
_ GradeSchoolTest.test_cannot_add_same_student_to_multiple_grades_in_the_roster _

self = <grade_school_test.GradeSchoolTest testMethod=test_cannot_add_same_student_to_multiple_grades_in_the_roster>

    def test_cannot_add_same_student_to_multiple_grades_in_the_roster(self):
        school = School()
        school.add_student(name="Blair", grade=2)
        school.add_student(name="James", grade=2)
        school.add_student(name="James", grade=3)
        school.add_student(name="Paul", grade=3)
        expected = [True, True, False, True]
>       self.assertEqual(school.added(), expected)
E       AssertionError: {2: ['Blair', 'James'], 3: ['Paul']} != [True, True, False, True]

grade_school_test.py:90: AssertionError
_ GradeSchoolTest.test_cannot_add_student_to_same_grade_in_the_roster_more_than_once _

self = <grade_school_test.GradeSchoolTest testMethod=test_cannot_add_student_to_same_grade_in_the_roster_more_than_once>

    def test_cannot_add_student_to_same_grade_in_the_roster_more_than_once(self):
        school = School()
        school.add_student(name="Blair", grade=2)
        school.add_student(name="James", grade=2)
        school.add_student(name="James", grade=2)
        school.add_student(name="Paul", grade=2)
        expected = [True, True, False, True]
>       self.assertEqual(school.added(), expected)
E       AssertionError: {2: ['Blair', 'James', 'Paul']} != [True, True, False, True]

grade_school_test.py:56: AssertionError
=========================== short test summary info ============================
FAILED grade_school_test.py::GradeSchoolTest::test_add_a_student - AssertionE...
FAILED grade_school_test.py::GradeSchoolTest::test_adding_multiple_students_in_the_same_grade_in_the_roster
FAILED grade_school_test.py::GradeSchoolTest::test_adding_students_in_multiple_grades
FAILED grade_school_test.py::GradeSchoolTest::test_cannot_add_same_student_to_multiple_grades_in_the_roster
FAILED grade_school_test.py::GradeSchoolTest::test_cannot_add_student_to_same_grade_in_the_roster_more_than_once
========================= 5 failed, 15 passed  =========================

```