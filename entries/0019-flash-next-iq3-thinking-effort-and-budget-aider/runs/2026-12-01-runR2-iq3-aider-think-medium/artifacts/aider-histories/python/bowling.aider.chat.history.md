
# aider chat started at 2026-12-01 08:02:22

> Aider v0.86.3.dev+less  
> Model: openai/local-flash-next-iq3-vulkan with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added bowling.py to the chat.  

#### # Instructions  
####   
#### Score a bowling game.  
####   
#### Bowling is a game where players roll a heavy ball to knock down pins arranged in a triangle.  
#### Write code to keep track of the score of a game of bowling.  
####   
#### ## Scoring Bowling  
####   
#### The game consists of 10 frames.  
#### A frame is composed of one or two ball throws with 10 pins standing at frame initialization.  
#### There are three cases for the tabulation of a frame.  
####   
#### - An open frame is where a score of less than 10 is recorded for the frame.  
####   In this case the score for the frame is the number of pins knocked down.  
####   
#### - A spare is where all ten pins are knocked down by the second throw.  
####   The total value of a spare is 10 plus the number of pins knocked down in their next throw.  
####   
#### - A strike is where all ten pins are knocked down by the first throw.  
####   The total value of a strike is 10 plus the number of pins knocked down in the next two throws.  
####   If a strike is immediately followed by a second strike, then the value of the first strike cannot be determined until the ball is thrown one more time.  
####   
#### Here is a three frame example:  
####   
#### |  Frame 1   |  Frame 2   |     Frame 3      |  
#### | :--------: | :--------: | :--------------: |  
#### | X (strike) | 5/ (spare) | 9 0 (open frame) |  
####   
#### Frame 1 is (10 + 5 + 5) = 20  
####   
#### Frame 2 is (5 + 5 + 9) = 19  
####   
#### Frame 3 is (9 + 0) = 9  
####   
#### This means the current running total is 48.  
####   
#### The tenth frame in the game is a special case.  
#### If someone throws a spare or a strike then they get one or two fill balls respectively.  
#### Fill balls exist to calculate the total of the 10th frame.  
#### Scoring a strike or spare on the fill ball does not give the player more fill balls.  
#### The total value of the 10th frame is the total number of pins knocked down.  
####   
#### For a tenth frame of X1/ (strike and a spare), the total value is 20.  
####   
#### For a tenth frame of XXX (three strikes), the total value is 30.  
####   
#### ## Requirements  
####   
#### Write code to keep track of the score of a game of bowling.  
#### It should support two operations:  
####   
#### - `roll(pins : int)` is called each time the player rolls a ball.  
####   The argument is the number of pins knocked down.  
#### - `score() : int` is called only at the very end of the game.  
####   It returns the total score for that game.  
#### # Instructions append  
####   
#### ## Exception messages  
####   
#### Sometimes it is necessary to [raise an exception](https://docs.python.org/3/tutorial/errors.html#raising-exceptions). When you do this, you should always include a **meaningful error message** to indicate what the source of the error is. This makes your code more readable and helps significantly with debugging. For situations where you know that the error source will be a certain type, you can choose to raise one of the [built in error types](https://docs.python.org/3/library/exceptions.html#base-classes), but should still include a meaningful message.  
####   
#### This particular exercise requires that you use the [raise statement](https://docs.python.org/3/reference/simple_stmts.html#the-raise-statement) to "throw" an error when the scoring or playing rules are not followed. The tests will only pass if you both `raise` the `exception` and include a message with it.  
####   
#### To raise a `ValueError` with a message, write the message as an argument to the `exception` type:  
####   
#### ```python  
#### # example when a bonus is attempted with an open frame  
#### raise IndexError("cannot throw bonus with an open tenth frame")  
####   
#### # example when fill balls are invalid  
#### raise ValueError("invalid fill balls")  
#### ```  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: bowling.py  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

Looking at this, I need to implement a bowling game scorer that:
1. Tracks rolls and validates them (0-10 pins, frame constraints)
2. Handles strikes, spares, and open frames across 10 frames
3. Handles the special 10th frame with bonus rolls
4. Raises appropriate exceptions for invalid states

I'll implement the game logic by storing all rolls and computing frame state from them, then scoring by iterating through frames.

bowling.py
```
class BowlingGame:
    def __init__(self):
        self.rolls = []

    def roll(self, pins):
        if pins < 0 or pins > 10:
            raise ValueError("pins must be between 0 and 10")

        frame, rolls_in_frame = self._get_current_state()

        if frame >= 10:
            raise IndexError("game is already over")

        if frame < 9:
            if rolls_in_frame == 1:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("pins cannot exceed 10 in a frame")
        else:
            if rolls_in_frame == 1:
                if self.rolls[-1] != 10 and self.rolls[-1] + pins > 10:
                    raise ValueError("pins cannot exceed 10 in a frame")
            elif rolls_in_frame == 2:
                first = self.rolls[-3]
                second = self.rolls[-2]
                if first == 10:
                    if second != 10 and second + pins > 10:
                        raise ValueError("pins cannot exceed 10 in a frame")
                elif first + second == 10:
                    pass
                else:
                    raise IndexError("cannot throw bonus with an open tenth frame")

        self.rolls.append(pins)

    def _get_current_state(self):
        frame = 0
        roll_idx = 0
        while roll_idx < len(self.rolls) and frame < 10:
            if frame == 9:
                remaining = len(self.rolls) - roll_idx
                if remaining == 0:
                    return frame, 0
                elif remaining == 1:
                    return frame, 1
                elif remaining == 2:
                    if self.rolls[roll_idx] == 10:
                        return frame, 2
                    elif self.rolls[roll_idx] + self.rolls[roll_idx + 1] == 10:
                        return frame, 2
                    else:
                        return frame + 1, 0
                else:
                    return frame + 1, 0
            else:
                if self.rolls[roll_idx] == 10:
                    frame += 1
                    roll_idx += 1
                elif roll_idx + 1 < len(self.rolls):
                    frame += 1
                    roll_idx += 2
                else:
                    return frame, 1
        return frame, 0

    def score(self):
        frame, _ = self._get_current_state()
        if frame < 10:
            raise IndexError("game is not complete")

        total = 0
        roll_idx = 0

        for _ in range(10):
            if self.rolls[roll_idx] == 10:
                total += 10 + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                roll_idx += 1
            elif self.rolls[roll_idx] + self.rolls[roll_idx + 1] == 10:
                total += 10 + self.rolls[roll_idx + 2]
                roll_idx += 2
            else:
                total += self.rolls[roll_idx] + self.rolls[roll_idx + 1]
                roll_idx += 2

        return total
```

> Tokens: 1.6k sent, 4.8k received.  
> Applied edit to bowling.py  
```
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0
rootdir: bowling
plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1
collected 31 items

bowling_test.py ..F..F.......F.............F.F.                          [100%]

=================================== FAILURES ===================================
_ BowlingTest.test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once _

self = <bowling_test.BowlingTest testMethod=test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once>

    def test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 7]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:46: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7506425a1bd0>, pins = 7

    def roll(self, pins):
        if pins < 0 or pins > 10:
            raise ValueError("pins must be between 0 and 10")
    
        frame, rolls_in_frame = self._get_current_state()
    
        if frame >= 10:
            raise IndexError("game is already over")
    
        if frame < 9:
            if rolls_in_frame == 1:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("pins cannot exceed 10 in a frame")
        else:
            if rolls_in_frame == 1:
                if self.rolls[-1] != 10 and self.rolls[-1] + pins > 10:
                    raise ValueError("pins cannot exceed 10 in a frame")
            elif rolls_in_frame == 2:
                first = self.rolls[-3]
                second = self.rolls[-2]
                if first == 10:
                    if second != 10 and second + pins > 10:
                        raise ValueError("pins cannot exceed 10 in a frame")
                elif first + second == 10:
                    pass
                else:
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:31: IndexError
_ BowlingTest.test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus _

self = <bowling_test.BowlingTest testMethod=test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus>

    def test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:92: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x750642559ed0>, pins = 10

    def roll(self, pins):
        if pins < 0 or pins > 10:
            raise ValueError("pins must be between 0 and 10")
    
        frame, rolls_in_frame = self._get_current_state()
    
        if frame >= 10:
            raise IndexError("game is already over")
    
        if frame < 9:
            if rolls_in_frame == 1:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("pins cannot exceed 10 in a frame")
        else:
            if rolls_in_frame == 1:
                if self.rolls[-1] != 10 and self.rolls[-1] + pins > 10:
                    raise ValueError("pins cannot exceed 10 in a frame")
            elif rolls_in_frame == 2:
                first = self.rolls[-3]
                second = self.rolls[-2]
                if first == 10:
                    if second != 10 and second + pins > 10:
                        raise ValueError("pins cannot exceed 10 in a frame")
                elif first + second == 10:
                    pass
                else:
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:31: IndexError
___________ BowlingTest.test_cannot_roll_after_bonus_roll_for_spare ____________

self = <bowling_test.BowlingTest testMethod=test_cannot_roll_after_bonus_roll_for_spare>

    def test_cannot_roll_after_bonus_roll_for_spare(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 2]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:201: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7506422d5a50>, pins = 2

    def roll(self, pins):
        if pins < 0 or pins > 10:
            raise ValueError("pins must be between 0 and 10")
    
        frame, rolls_in_frame = self._get_current_state()
    
        if frame >= 10:
            raise IndexError("game is already over")
    
        if frame < 9:
            if rolls_in_frame == 1:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("pins cannot exceed 10 in a frame")
        else:
            if rolls_in_frame == 1:
                if self.rolls[-1] != 10 and self.rolls[-1] + pins > 10:
                    raise ValueError("pins cannot exceed 10 in a frame")
            elif rolls_in_frame == 2:
                first = self.rolls[-3]
                second = self.rolls[-2]
                if first == 10:
                    if second != 10 and second + pins > 10:
                        raise ValueError("pins cannot exceed 10 in a frame")
                elif first + second == 10:
                    pass
                else:
>                   raise IndexError("cannot throw bonus with an open tenth frame")
E                   IndexError: cannot throw bonus with an open tenth frame

bowling.py:31: IndexError
_ BowlingTest.test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike _

self = <bowling_test.BowlingTest testMethod=test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike>

    def test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 6]
        game = self.roll_new_game(rolls)
>       with self.assertRaisesWithMessage(Exception):
E       AssertionError: Exception not raised

bowling_test.py:146: AssertionError
_ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _

self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>

    def test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 5]
        game = self.roll_new_game(rolls)
>       with self.assertRaisesWithMessage(Exception):
E       AssertionError: Exception not raised

bowling_test.py:131: AssertionError
=========================== short test summary info ============================
FAILED bowling_test.py::BowlingTest::test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once
FAILED bowling_test.py::BowlingTest::test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus
FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_roll_for_spare
FAILED bowling_test.py::BowlingTest::test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
========================= 5 failed, 26 passed  =========================

```
#### ============================= test session starts ==============================  
#### platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0  
#### rootdir: bowling  
#### plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1  
#### collected 31 items  
####   
#### bowling_test.py ..F..F.......F.............F.F.                          [100%]  
####   
#### =================================== FAILURES ===================================  
#### _ BowlingTest.test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once>  
####   
####     def test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 7]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:46:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7506425a1bd0>, pins = 7  
####   
####     def roll(self, pins):  
####         if pins < 0 or pins > 10:  
####             raise ValueError("pins must be between 0 and 10")  
####       
####         frame, rolls_in_frame = self._get_current_state()  
####       
####         if frame >= 10:  
####             raise IndexError("game is already over")  
####       
####         if frame < 9:  
####             if rolls_in_frame == 1:  
####                 if self.rolls[-1] + pins > 10:  
####                     raise ValueError("pins cannot exceed 10 in a frame")  
####         else:  
####             if rolls_in_frame == 1:  
####                 if self.rolls[-1] != 10 and self.rolls[-1] + pins > 10:  
####                     raise ValueError("pins cannot exceed 10 in a frame")  
####             elif rolls_in_frame == 2:  
####                 first = self.rolls[-3]  
####                 second = self.rolls[-2]  
####                 if first == 10:  
####                     if second != 10 and second + pins > 10:  
####                         raise ValueError("pins cannot exceed 10 in a frame")  
####                 elif first + second == 10:  
####                     pass  
####                 else:  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:31: IndexError  
#### _ BowlingTest.test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus>  
####   
####     def test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:92:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x750642559ed0>, pins = 10  
####   
####     def roll(self, pins):  
####         if pins < 0 or pins > 10:  
####             raise ValueError("pins must be between 0 and 10")  
####       
####         frame, rolls_in_frame = self._get_current_state()  
####       
####         if frame >= 10:  
####             raise IndexError("game is already over")  
####       
####         if frame < 9:  
####             if rolls_in_frame == 1:  
####                 if self.rolls[-1] + pins > 10:  
####                     raise ValueError("pins cannot exceed 10 in a frame")  
####         else:  
####             if rolls_in_frame == 1:  
####                 if self.rolls[-1] != 10 and self.rolls[-1] + pins > 10:  
####                     raise ValueError("pins cannot exceed 10 in a frame")  
####             elif rolls_in_frame == 2:  
####                 first = self.rolls[-3]  
####                 second = self.rolls[-2]  
####                 if first == 10:  
####                     if second != 10 and second + pins > 10:  
####                         raise ValueError("pins cannot exceed 10 in a frame")  
####                 elif first + second == 10:  
####                     pass  
####                 else:  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:31: IndexError  
#### ___________ BowlingTest.test_cannot_roll_after_bonus_roll_for_spare ____________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_cannot_roll_after_bonus_roll_for_spare>  
####   
####     def test_cannot_roll_after_bonus_roll_for_spare(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3, 2]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:201:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x7506422d5a50>, pins = 2  
####   
####     def roll(self, pins):  
####         if pins < 0 or pins > 10:  
####             raise ValueError("pins must be between 0 and 10")  
####       
####         frame, rolls_in_frame = self._get_current_state()  
####       
####         if frame >= 10:  
####             raise IndexError("game is already over")  
####       
####         if frame < 9:  
####             if rolls_in_frame == 1:  
####                 if self.rolls[-1] + pins > 10:  
####                     raise ValueError("pins cannot exceed 10 in a frame")  
####         else:  
####             if rolls_in_frame == 1:  
####                 if self.rolls[-1] != 10 and self.rolls[-1] + pins > 10:  
####                     raise ValueError("pins cannot exceed 10 in a frame")  
####             elif rolls_in_frame == 2:  
####                 first = self.rolls[-3]  
####                 second = self.rolls[-2]  
####                 if first == 10:  
####                     if second != 10 and second + pins > 10:  
####                         raise ValueError("pins cannot exceed 10 in a frame")  
####                 elif first + second == 10:  
####                     pass  
####                 else:  
#### >                   raise IndexError("cannot throw bonus with an open tenth frame")  
#### E                   IndexError: cannot throw bonus with an open tenth frame  
####   
#### bowling.py:31: IndexError  
#### _ BowlingTest.test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike>  
####   
####     def test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 6]  
####         game = self.roll_new_game(rolls)  
#### >       with self.assertRaisesWithMessage(Exception):  
#### E       AssertionError: Exception not raised  
####   
#### bowling_test.py:146: AssertionError  
#### _ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>  
####   
####     def test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 5]  
####         game = self.roll_new_game(rolls)  
#### >       with self.assertRaisesWithMessage(Exception):  
#### E       AssertionError: Exception not raised  
####   
#### bowling_test.py:131: AssertionError  
#### =========================== short test summary info ============================  
#### FAILED bowling_test.py::BowlingTest::test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once  
#### FAILED bowling_test.py::BowlingTest::test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus  
#### FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_roll_for_spare  
#### FAILED bowling_test.py::BowlingTest::test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike  
#### FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points  
#### ========================= 5 failed, 26 passed  =========================  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in bowling.py to resolve the errors.  

Looking at the failing tests, the core issue is in the 10th frame validation logic. The code uses `self.rolls[-3]` and `self.rolls[-2]` to reference the first two rolls of the 10th frame, but these absolute indices from the end of the list don't correctly identify the 10th frame's rolls when there are preceding frames.

I need to track the starting index of the current frame so the validation logic correctly references the 10th frame's rolls.

bowling.py
```
class BowlingGame:
    def __init__(self):
        self.rolls = []

    def roll(self, pins):
        if pins < 0 or pins > 10:
            raise ValueError("pins must be between 0 and 10")

        frame, rolls_in_frame, frame_start = self._get_current_state()

        if frame >= 10:
            raise IndexError("game is already over")

        if frame < 9:
            if rolls_in_frame == 1:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("pins cannot exceed 10 in a frame")
        else:
            if rolls_in_frame == 1:
                if self.rolls[frame_start] != 10 and self.rolls[frame_start] + pins > 10:
                    raise ValueError("pins cannot exceed 10 in a frame")
            elif rolls_in_frame == 2:
                first = self.rolls[frame_start]
                second = self.rolls[frame_start + 1]
                if first == 10:
                    if second != 10 and second + pins > 10:
                        raise ValueError("pins cannot exceed 10 in a frame")
                elif first + second == 10:
                    pass
                else:
                    raise IndexError("cannot throw bonus with an open tenth frame")

        self.rolls.append(pins)

    def _get_current_state(self):
        frame = 0
        roll_idx = 0
        while roll_idx < len(self.rolls) and frame < 10:
            if frame == 9:
                remaining = len(self.rolls) - roll_idx
                if remaining == 0:
                    return frame, 0, roll_idx
                elif remaining == 1:
                    return frame, 1, roll_idx
                elif remaining == 2:
                    if self.rolls[roll_idx] == 10:
                        return frame, 2, roll_idx
                    elif self.rolls[roll_idx] + self.rolls[roll_idx + 1] == 10:
                        return frame, 2, roll_idx
                    else:
                        return frame + 1, 0, roll_idx
                else:
                    return frame + 1, 0, roll_idx
            else:
                if self.rolls[roll_idx] == 10:
                    frame += 1
                    roll_idx += 1
                elif roll_idx + 1 < len(self.rolls):
                    frame += 1
                    roll_idx += 2
                else:
                    return frame, 1, roll_idx
        return frame, 0, roll_idx

    def score(self):
        frame, _, _ = self._get_current_state()
        if frame < 10:
            raise IndexError("game is not complete")

        total = 0
        roll_idx = 0

        for _ in range(10):
            if self.rolls[roll_idx] == 10:
                total += 10 + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                roll_idx += 1
            elif self.rolls[roll_idx] + self.rolls[roll_idx + 1] == 10:
                total += 10 + self.rolls[roll_idx + 2]
                roll_idx += 2
            else:
                total += self.rolls[roll_idx] + self.rolls[roll_idx + 1]
                roll_idx += 2

        return total
```

The key changes:
1. `_get_current_state()` now returns a third value `frame_start` — the index where the current frame's rolls begin.
2. In `roll()`, the 10th frame validation uses `self.rolls[frame_start]` and `self.rolls[frame_start + 1]` instead of `self.rolls[-3]` and `self.rolls[-2]`, which correctly identifies the first two rolls of the 10th frame regardless of how many rolls came before.
3. `score()` updated to unpack the 3-tuple from `_get_current_state()`.

> Tokens: 5.8k sent, 3.8k received.  
> Applied edit to bowling.py  
```
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0
rootdir: bowling
plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1
collected 31 items

bowling_test.py ...............................                          [100%]

============================== 31 passed  ==============================

```