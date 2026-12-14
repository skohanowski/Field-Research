
# aider chat started at 2026-12-07 02:20:04

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-hip with whole edit format  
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

I'll implement the bowling game scoring logic with proper validation.

bowling.py
```
class BowlingGame:
    def __init__(self):
        self.rolls = []

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("pins cannot be negative")

        frame_number = self._current_frame_number()

        if frame_number < 9:
            self._roll_normal_frame(pins)
        else:
            self._roll_tenth_frame(pins)

    def _current_frame_number(self):
        """Return the 0-indexed frame number we are currently on."""
        roll_index = 0
        for frame in range(10):
            if frame < 9:
                rolls_in_frame = 2 if self._is_frame_complete(roll_index) else 1
            else:
                rolls_in_frame = self._tenth_frame_rolls_needed()
            if roll_index + rolls_in_frame > len(self.rolls):
                return frame
            roll_index += rolls_in_frame
        return 9

    def _is_frame_complete(self, roll_index):
        """A frame (0-8) is complete after a strike or two rolls."""
        if roll_index >= len(self.rolls):
            return False
        if self.rolls[roll_index] == 10:
            return True
        if roll_index + 1 >= len(self.rolls):
            return False
        return True

    def _tenth_frame_rolls_needed(self):
        """Number of rolls the tenth frame will take given what's been thrown."""
        base = 18  # rolls used by frames 0-8
        if base >= len(self.rolls):
            return 2
        first = self.rolls[base]
        if first == 10:
            return 3
        if base + 1 < len(self.rolls) and first + self.rolls[base + 1] == 10:
            return 3
        return 2

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index

        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
            first = self.rolls[roll_index]
            if first == 10:
                raise ValueError("cannot roll again after a strike")
            if pins > 10 - first:
                raise ValueError("second ball of a frame cannot knock down more than the remaining pins")
            self.rolls.append(pins)

    def _roll_tenth_frame(self, pins):
        base = 18
        rolls_in_frame = len(self.rolls) - base

        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of the tenth frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        elif rolls_in_frame == 1:
            first = self.rolls[base]
            if first == 10:
                if pins > 10:
                    raise ValueError("fill ball cannot knock down more than 10 pins")
                self.rolls.append(pins)
            else:
                if pins > 10 - first:
                    raise ValueError("second ball of the tenth frame cannot knock down more than the remaining pins")
                self.rolls.append(pins)
        else:
            if self.rolls[base] != 10 and self.rolls[base] + self.rolls[base + 1] != 10:
                raise ValueError("cannot throw a fill ball with an open tenth frame")
            if pins > 10:
                raise ValueError("fill ball cannot knock down more than 10 pins")
            self.rolls.append(pins)

    def _roll_index_of_frame(self, frame_number):
        roll_index = 0
        for frame in range(frame_number):
            if frame < 9:
                roll_index += 2
            else:
                roll_index += self._tenth_frame_rolls_needed()
        return roll_index

    def score(self):
        if len(self.rolls) < 20:
            raise ValueError("there are not enough rolls to score the game")

        total = 0
        roll_index = 0

        for frame in range(10):
            if frame < 9:
                if self._is_strike(roll_index):
                    total += 10 + self._strike_bonus(roll_index)
                    roll_index += 1
                elif self._is_spare(roll_index):
                    total += 10 + self._spare_bonus(roll_index)
                    roll_index += 2
                else:
                    total += self.rolls[roll_index] + self.rolls[roll_index + 1]
                    roll_index += 2
            else:
                total += sum(self.rolls[roll_index:])
                roll_index += len(self.rolls) - roll_index

        return total

    def _is_strike(self, roll_index):
        return self.rolls[roll_index] == 10

    def _is_spare(self, roll_index):
        return self.rolls[roll_index] + self.rolls[roll_index + 1] == 10

    def _strike_bonus(self, roll_index):
        """The next two rolls after a strike."""
        bonus = []
        idx = roll_index + 1
        while len(bonus) < 2 and idx < len(self.rolls):
            bonus.append(self.rolls[idx])
            idx += 1
        if len(bonus) < 2:
            raise ValueError("score is not calculable with the rolls received")
        return sum(bonus)

    def _spare_bonus(self, roll_index):
        """The next roll after a spare."""
        if roll_index + 2 >= len(self.rolls):
            raise ValueError("score is not calculable with the rolls received")
        return self.rolls[roll_index + 2]
```

Key points of the implementation:

- **`roll(pins)`** validates the input and enforces the rules of each frame:
  - Frames 1–9: max 10 pins on the first ball, second ball can't exceed the remaining pins, and no extra ball after a strike.
  - Frame 10: a strike or spare earns fill balls; an open tenth frame rejects any extra ball.
- **`score()`** walks the roll list frame by frame, adding strike/spare bonuses from the following rolls. The tenth frame is simply the sum of its own rolls (including fill balls), since no bonuses carry past the game.
- Meaningful `ValueError` messages are raised for invalid rolls and for scoring an incomplete game.

> Tokens: 1.7k sent, 1.6k received.  
> Applied edit to bowling.py  
```
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0
rootdir: bowling
plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1
collected 31 items

bowling_test.py .FFFFFFF.FFFFFFFFFFFFF.FFFFFFF.                          [100%]

=================================== FAILURES ===================================
________ BowlingTest.test_a_spare_followed_by_zeros_is_worth_ten_points ________

self = <bowling_test.BowlingTest testMethod=test_a_spare_followed_by_zeros_is_worth_ten_points>

    def test_a_spare_followed_by_zeros_is_worth_ten_points(self):
        rolls = [6, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:31: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe439a10>, pins = 4

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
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
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe47b9d0>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
___ BowlingTest.test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll ___

self = <bowling_test.BowlingTest testMethod=test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll>

    def test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll(self):
        rolls = [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:51: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe13d650>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
            first = self.rolls[roll_index]
            if first == 10:
>               raise ValueError("cannot roll again after a strike")
E               ValueError: cannot roll again after a strike

bowling.py:65: ValueError
_ BowlingTest.test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once _

self = <bowling_test.BowlingTest testMethod=test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once>

    def test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 1]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:70: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe144090>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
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
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe121350>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
________________ BowlingTest.test_all_strikes_is_a_perfect_game ________________

self = <bowling_test.BowlingTest testMethod=test_all_strikes_is_a_perfect_game>

    def test_all_strikes_is_a_perfect_game(self):
        rolls = [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:97: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe130210>, pins = 10

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
            first = self.rolls[roll_index]
            if first == 10:
>               raise ValueError("cannot roll again after a strike")
E               ValueError: cannot roll again after a strike

bowling.py:65: ValueError
_____________ BowlingTest.test_an_incomplete_game_cannot_be_scored _____________

self = <bowling_test.BowlingTest testMethod=test_an_incomplete_game_cannot_be_scored>

    def test_an_incomplete_game_cannot_be_scored(self):
        rolls = [0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:165: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe4393d0>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
_ BowlingTest.test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _

self = <bowling_test.BowlingTest testMethod=test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>

    def test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:122: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe159c10>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
_ BowlingTest.test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _

self = <bowling_test.BowlingTest testMethod=test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>

    def test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:195: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe40a390>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
_ BowlingTest.test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _

self = <bowling_test.BowlingTest testMethod=test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>

    def test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:179: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe180fd0>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
_ BowlingTest.test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _

self = <bowling_test.BowlingTest testMethod=test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>

    def test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:187: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe124390>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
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
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe3b7350>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
__________ BowlingTest.test_cannot_roll_after_bonus_rolls_for_strike ___________

self = <bowling_test.BowlingTest testMethod=test_cannot_roll_after_bonus_rolls_for_strike>

    def test_cannot_roll_after_bonus_rolls_for_strike(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 3, 2]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:207: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe171f90>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
_________ BowlingTest.test_cannot_roll_if_game_already_has_ten_frames __________

self = <bowling_test.BowlingTest testMethod=test_cannot_roll_if_game_already_has_ten_frames>

    def test_cannot_roll_if_game_already_has_ten_frames(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:171: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe131d90>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
________ BowlingTest.test_consecutive_spares_each_get_a_one_roll_bonus _________

self = <bowling_test.BowlingTest testMethod=test_consecutive_spares_each_get_a_one_roll_bonus>

    def test_consecutive_spares_each_get_a_one_roll_bonus(self):
        rolls = [5, 5, 3, 7, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:41: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe438710>, pins = 5

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
_______ BowlingTest.test_consecutive_strikes_each_get_the_two_roll_bonus _______

self = <bowling_test.BowlingTest testMethod=test_consecutive_strikes_each_get_the_two_roll_bonus>

    def test_consecutive_strikes_each_get_the_two_roll_bonus(self):
        rolls = [10, 10, 10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:63: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe122350>, pins = 10

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
            first = self.rolls[roll_index]
            if first == 10:
>               raise ValueError("cannot roll again after a strike")
E               ValueError: cannot roll again after a strike

bowling.py:65: ValueError
_ BowlingTest.test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points _

self = <bowling_test.BowlingTest testMethod=test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points>

    def test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 0, 1]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:85: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe12fd50>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
__ BowlingTest.test_points_scored_in_the_roll_after_a_spare_are_counted_twice __

self = <bowling_test.BowlingTest testMethod=test_points_scored_in_the_roll_after_a_spare_are_counted_twice>

    def test_points_scored_in_the_roll_after_a_spare_are_counted_twice(self):
        rolls = [6, 4, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:36: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe1461d0>, pins = 4

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
_ BowlingTest.test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus _

self = <bowling_test.BowlingTest testMethod=test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus>

    def test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus(
        self,
    ):
        rolls = [10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:58: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe127a90>, pins = 5

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
            first = self.rolls[roll_index]
            if first == 10:
>               raise ValueError("cannot roll again after a strike")
E               ValueError: cannot roll again after a strike

bowling.py:65: ValueError
_ BowlingTest.test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll _

self = <bowling_test.BowlingTest testMethod=test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll>

    def test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 3]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:75: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe11ef10>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
_ BowlingTest.test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _

self = <bowling_test.BowlingTest testMethod=test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>

    def test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:153: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe13fe90>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
________ BowlingTest.test_should_be_able_to_score_a_game_with_all_zeros ________

self = <bowling_test.BowlingTest testMethod=test_should_be_able_to_score_a_game_with_all_zeros>

    def test_should_be_able_to_score_a_game_with_all_zeros(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:21: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe130890>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
__ BowlingTest.test_should_be_able_to_score_a_game_with_no_strikes_or_spares ___

self = <bowling_test.BowlingTest testMethod=test_should_be_able_to_score_a_game_with_no_strikes_or_spares>

    def test_should_be_able_to_score_a_game_with_no_strikes_or_spares(self):
        rolls = [3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:26: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe117190>, pins = 6

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
___ BowlingTest.test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls ____

self = <bowling_test.BowlingTest testMethod=test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls>

    def test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:80: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe183950>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
_ BowlingTest.test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike _

self = <bowling_test.BowlingTest testMethod=test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike>

    def test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 6]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:145: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe15cf10>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
_ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike _

self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike>

    def test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 6]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:138: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe158490>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
_ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _

self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>

    def test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 5]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:130: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:14: in roll
    self._roll_normal_frame(pins)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x705ebe172d10>, pins = 0

    def _roll_normal_frame(self, pins):
        frame_number = self._current_frame_number()
        roll_index = self._roll_index_of_frame(frame_number)
        rolls_in_frame = len(self.rolls) - roll_index
    
        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
>           first = self.rolls[roll_index]
                    ^^^^^^^^^^^^^^^^^^^^^^
E           IndexError: list index out of range

bowling.py:63: IndexError
=========================== short test summary info ============================
FAILED bowling_test.py::BowlingTest::test_a_spare_followed_by_zeros_is_worth_ten_points
FAILED bowling_test.py::BowlingTest::test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once
FAILED bowling_test.py::BowlingTest::test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll
FAILED bowling_test.py::BowlingTest::test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once
FAILED bowling_test.py::BowlingTest::test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus
FAILED bowling_test.py::BowlingTest::test_all_strikes_is_a_perfect_game - Val...
FAILED bowling_test.py::BowlingTest::test_an_incomplete_game_cannot_be_scored
FAILED bowling_test.py::BowlingTest::test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
FAILED bowling_test.py::BowlingTest::test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_roll_for_spare
FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_rolls_for_strike
FAILED bowling_test.py::BowlingTest::test_cannot_roll_if_game_already_has_ten_frames
FAILED bowling_test.py::BowlingTest::test_consecutive_spares_each_get_a_one_roll_bonus
FAILED bowling_test.py::BowlingTest::test_consecutive_strikes_each_get_the_two_roll_bonus
FAILED bowling_test.py::BowlingTest::test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points
FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_roll_after_a_spare_are_counted_twice
FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus
FAILED bowling_test.py::BowlingTest::test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll
FAILED bowling_test.py::BowlingTest::test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_all_zeros
FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_no_strikes_or_spares
FAILED bowling_test.py::BowlingTest::test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls
FAILED bowling_test.py::BowlingTest::test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
========================= 27 failed, 4 passed  =========================

```
#### ============================= test session starts ==============================  
#### platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0  
#### rootdir: bowling  
#### plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1  
#### collected 31 items  
####   
#### bowling_test.py .FFFFFFF.FFFFFFFFFFFFF.FFFFFFF.                          [100%]  
####   
#### =================================== FAILURES ===================================  
#### ________ BowlingTest.test_a_spare_followed_by_zeros_is_worth_ten_points ________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_a_spare_followed_by_zeros_is_worth_ten_points>  
####   
####     def test_a_spare_followed_by_zeros_is_worth_ten_points(self):  
####         rolls = [6, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:31:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe439a10>, pins = 4  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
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
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe47b9d0>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### ___ BowlingTest.test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll ___  
####   
#### self = <bowling_test.BowlingTest testMethod=test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll>  
####   
####     def test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll(self):  
####         rolls = [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:51:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe13d650>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
####             first = self.rolls[roll_index]  
####             if first == 10:  
#### >               raise ValueError("cannot roll again after a strike")  
#### E               ValueError: cannot roll again after a strike  
####   
#### bowling.py:65: ValueError  
#### _ BowlingTest.test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once>  
####   
####     def test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 1]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:70:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe144090>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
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
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe121350>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### ________________ BowlingTest.test_all_strikes_is_a_perfect_game ________________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_all_strikes_is_a_perfect_game>  
####   
####     def test_all_strikes_is_a_perfect_game(self):  
####         rolls = [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:97:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe130210>, pins = 10  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
####             first = self.rolls[roll_index]  
####             if first == 10:  
#### >               raise ValueError("cannot roll again after a strike")  
#### E               ValueError: cannot roll again after a strike  
####   
#### bowling.py:65: ValueError  
#### _____________ BowlingTest.test_an_incomplete_game_cannot_be_scored _____________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_an_incomplete_game_cannot_be_scored>  
####   
####     def test_an_incomplete_game_cannot_be_scored(self):  
####         rolls = [0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:165:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe4393d0>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### _ BowlingTest.test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>  
####   
####     def test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:122:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe159c10>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### _ BowlingTest.test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>  
####   
####     def test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:195:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe40a390>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### _ BowlingTest.test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>  
####   
####     def test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:179:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe180fd0>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### _ BowlingTest.test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>  
####   
####     def test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:187:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe124390>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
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
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe3b7350>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### __________ BowlingTest.test_cannot_roll_after_bonus_rolls_for_strike ___________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_cannot_roll_after_bonus_rolls_for_strike>  
####   
####     def test_cannot_roll_after_bonus_rolls_for_strike(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 3, 2]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:207:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe171f90>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### _________ BowlingTest.test_cannot_roll_if_game_already_has_ten_frames __________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_cannot_roll_if_game_already_has_ten_frames>  
####   
####     def test_cannot_roll_if_game_already_has_ten_frames(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:171:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe131d90>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### ________ BowlingTest.test_consecutive_spares_each_get_a_one_roll_bonus _________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_consecutive_spares_each_get_a_one_roll_bonus>  
####   
####     def test_consecutive_spares_each_get_a_one_roll_bonus(self):  
####         rolls = [5, 5, 3, 7, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:41:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe438710>, pins = 5  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### _______ BowlingTest.test_consecutive_strikes_each_get_the_two_roll_bonus _______  
####   
#### self = <bowling_test.BowlingTest testMethod=test_consecutive_strikes_each_get_the_two_roll_bonus>  
####   
####     def test_consecutive_strikes_each_get_the_two_roll_bonus(self):  
####         rolls = [10, 10, 10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:63:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe122350>, pins = 10  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
####             first = self.rolls[roll_index]  
####             if first == 10:  
#### >               raise ValueError("cannot roll again after a strike")  
#### E               ValueError: cannot roll again after a strike  
####   
#### bowling.py:65: ValueError  
#### _ BowlingTest.test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points>  
####   
####     def test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 0, 1]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:85:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe12fd50>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### __ BowlingTest.test_points_scored_in_the_roll_after_a_spare_are_counted_twice __  
####   
#### self = <bowling_test.BowlingTest testMethod=test_points_scored_in_the_roll_after_a_spare_are_counted_twice>  
####   
####     def test_points_scored_in_the_roll_after_a_spare_are_counted_twice(self):  
####         rolls = [6, 4, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:36:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe1461d0>, pins = 4  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### _ BowlingTest.test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus>  
####   
####     def test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus(  
####         self,  
####     ):  
####         rolls = [10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:58:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe127a90>, pins = 5  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
####             first = self.rolls[roll_index]  
####             if first == 10:  
#### >               raise ValueError("cannot roll again after a strike")  
#### E               ValueError: cannot roll again after a strike  
####   
#### bowling.py:65: ValueError  
#### _ BowlingTest.test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll>  
####   
####     def test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 3]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:75:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe11ef10>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### _ BowlingTest.test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>  
####   
####     def test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:153:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe13fe90>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### ________ BowlingTest.test_should_be_able_to_score_a_game_with_all_zeros ________  
####   
#### self = <bowling_test.BowlingTest testMethod=test_should_be_able_to_score_a_game_with_all_zeros>  
####   
####     def test_should_be_able_to_score_a_game_with_all_zeros(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:21:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe130890>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### __ BowlingTest.test_should_be_able_to_score_a_game_with_no_strikes_or_spares ___  
####   
#### self = <bowling_test.BowlingTest testMethod=test_should_be_able_to_score_a_game_with_no_strikes_or_spares>  
####   
####     def test_should_be_able_to_score_a_game_with_no_strikes_or_spares(self):  
####         rolls = [3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:26:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe117190>, pins = 6  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### ___ BowlingTest.test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls ____  
####   
#### self = <bowling_test.BowlingTest testMethod=test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls>  
####   
####     def test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls(self):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 10]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:80:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe183950>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### _ BowlingTest.test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike>  
####   
####     def test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 6]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:145:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe15cf10>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### _ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike>  
####   
####     def test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 6]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:138:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe158490>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### _ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _  
####   
#### self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>  
####   
####     def test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(  
####         self,  
####     ):  
####         rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 5]  
#### >       game = self.roll_new_game(rolls)  
####                ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   
#### bowling_test.py:130:   
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
#### bowling_test.py:16: in roll_new_game  
####     game.roll(roll)  
#### bowling.py:14: in roll  
####     self._roll_normal_frame(pins)  
#### _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _   
####   
#### self = <bowling.BowlingGame object at 0x705ebe172d10>, pins = 0  
####   
####     def _roll_normal_frame(self, pins):  
####         frame_number = self._current_frame_number()  
####         roll_index = self._roll_index_of_frame(frame_number)  
####         rolls_in_frame = len(self.rolls) - roll_index  
####       
####         if rolls_in_frame == 0:  
####             if pins > 10:  
####                 raise ValueError("first ball of a frame cannot knock down more than 10 pins")  
####             self.rolls.append(pins)  
####         else:  
#### >           first = self.rolls[roll_index]  
####                     ^^^^^^^^^^^^^^^^^^^^^^  
#### E           IndexError: list index out of range  
####   
#### bowling.py:63: IndexError  
#### =========================== short test summary info ============================  
#### FAILED bowling_test.py::BowlingTest::test_a_spare_followed_by_zeros_is_worth_ten_points  
#### FAILED bowling_test.py::BowlingTest::test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once  
#### FAILED bowling_test.py::BowlingTest::test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll  
#### FAILED bowling_test.py::BowlingTest::test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once  
#### FAILED bowling_test.py::BowlingTest::test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus  
#### FAILED bowling_test.py::BowlingTest::test_all_strikes_is_a_perfect_game - Val...  
#### FAILED bowling_test.py::BowlingTest::test_an_incomplete_game_cannot_be_scored  
#### FAILED bowling_test.py::BowlingTest::test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points  
#### FAILED bowling_test.py::BowlingTest::test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated  
#### FAILED bowling_test.py::BowlingTest::test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated  
#### FAILED bowling_test.py::BowlingTest::test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated  
#### FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_roll_for_spare  
#### FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_rolls_for_strike  
#### FAILED bowling_test.py::BowlingTest::test_cannot_roll_if_game_already_has_ten_frames  
#### FAILED bowling_test.py::BowlingTest::test_consecutive_spares_each_get_a_one_roll_bonus  
#### FAILED bowling_test.py::BowlingTest::test_consecutive_strikes_each_get_the_two_roll_bonus  
#### FAILED bowling_test.py::BowlingTest::test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points  
#### FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_roll_after_a_spare_are_counted_twice  
#### FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus  
#### FAILED bowling_test.py::BowlingTest::test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll  
#### FAILED bowling_test.py::BowlingTest::test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points  
#### FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_all_zeros  
#### FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_no_strikes_or_spares  
#### FAILED bowling_test.py::BowlingTest::test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls  
#### FAILED bowling_test.py::BowlingTest::test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike  
#### FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike  
#### FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points  
#### ========================= 27 failed, 4 passed  =========================  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in bowling.py to resolve the errors.  

The bug was in `_roll_normal_frame`: it computed `rolls_in_frame` as `len(self.rolls) - roll_index`, which counts *all* rolls after the frame's start (including later frames), so it was never `0` after the first roll. I now track the roll index of the current frame directly and use the number of rolls actually made *within* that frame.

bowling.py
```
class BowlingGame:
    """Keeps track of the rolls of a ten-frame game of bowling."""

    def __init__(self):
        self.rolls = []

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool):
            raise ValueError("pins must be an integer")
        if pins < 0:
            raise ValueError("pins cannot be negative")

        if self._is_game_complete():
            raise ValueError("cannot roll after the game is over")

        if self._is_tenth_frame():
            self._roll_tenth_frame(pins)
        else:
            self._roll_normal_frame(pins)

    def score(self):
        if len(self.rolls) < 20:
            raise ValueError("there are not enough rolls to score the game")

        total = 0
        roll_index = 0

        for frame in range(10):
            if frame < 9:
                if self._is_strike(roll_index):
                    total += 10 + self._strike_bonus(roll_index)
                    roll_index += 1
                elif self._is_spare(roll_index):
                    total += 10 + self._spare_bonus(roll_index)
                    roll_index += 2
                else:
                    total += self.rolls[roll_index] + self.rolls[roll_index + 1]
                    roll_index += 2
            else:
                total += sum(self.rolls[roll_index:])

        return total

    def _roll_index_of_frame(self, frame_number):
        """Index of the first roll belonging to the given (0-indexed) frame."""
        return frame_number * 2

    def _rolls_in_current_frame(self):
        """How many rolls have already been made in the frame being played."""
        return len(self.rolls) - self._roll_index_of_frame(self._current_frame_number())

    def _current_frame_number(self):
        """The 0-indexed frame currently being played."""
        roll_index = 0
        for frame in range(10):
            if frame < 9:
                rolls_in_frame = 1 if self._is_strike(roll_index) else 2
            else:
                rolls_in_frame = self._tenth_frame_rolls_needed()
            if roll_index + rolls_in_frame > len(self.rolls):
                return frame
            roll_index += rolls_in_frame
        return 9

    def _is_tenth_frame(self):
        return self._current_frame_number() == 9

    def _is_game_complete(self):
        return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()

    def _tenth_frame_rolls_needed(self):
        """How many rolls the tenth frame takes, given what has been thrown."""
        base = self._roll_index_of_frame(9)
        if base >= len(self.rolls):
            return 2
        first = self.rolls[base]
        if first == 10:
            return 3
        if base + 1 < len(self.rolls) and first + self.rolls[base + 1] == 10:
            return 3
        return 2

    def _roll_normal_frame(self, pins):
        roll_index = self._roll_index_of_frame(self._current_frame_number())
        rolls_in_frame = self._rolls_in_current_frame()

        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of a frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        else:
            first = self.rolls[roll_index]
            if first == 10:
                raise ValueError("cannot roll again after a strike")
            if pins > 10 - first:
                raise ValueError("second ball of a frame cannot knock down more than the remaining pins")
            self.rolls.append(pins)

    def _roll_tenth_frame(self, pins):
        roll_index = self._roll_index_of_frame(9)
        rolls_in_frame = self._rolls_in_current_frame()

        if rolls_in_frame == 0:
            if pins > 10:
                raise ValueError("first ball of the tenth frame cannot knock down more than 10 pins")
            self.rolls.append(pins)
        elif rolls_in_frame == 1:
            first = self.rolls[roll_index]
            if first == 10:
                if pins > 10:
                    raise ValueError("fill ball cannot knock down more than 10 pins")
                self.rolls.append(pins)
            else:
                if pins > 10 - first:
                    raise ValueError("second ball of the tenth frame cannot knock down more than the remaining pins")
                self.rolls.append(pins)
        else:
            first = self.rolls[roll_index]
            second = self.rolls[roll_index + 1]
            if first != 10 and first + second != 10:
                raise ValueError("cannot throw a fill ball with an open tenth frame")
            if first == 10 and second == 10 and pins > 10:
                raise ValueError("fill ball cannot knock down more than 10 pins")
            if first == 10 and second != 10 and pins > 10 - second:
                raise ValueError("fill ball cannot knock down more than the remaining pins")
            if first != 10 and pins > 10:
                raise ValueError("fill ball cannot knock down more than 10 pins")
            self.rolls.append(pins)

    def _is_strike(self, roll_index):
        return self.rolls[roll_index] == 10

    def _is_spare(self, roll_index):
        return self.rolls[roll_index] + self.rolls[roll_index + 1] == 10

    def _strike_bonus(self, roll_index):
        """The next two rolls after a strike."""
        bonus = []
        idx = roll_index + 1
        while len(bonus) < 2 and idx < len(self.rolls):
            bonus.append(self.rolls[idx])
            idx += 1
        if len(bonus) < 2:
            raise ValueError("score is not calculable with the rolls received")
        return sum(bonus)

    def _spare_bonus(self, roll_index):
        """The next roll after a spare."""
        if roll_index + 2 >= len(self.rolls):
            raise ValueError("score is not calculable with the rolls received")
        return self.rolls[roll_index + 2]
```

Summary of the fixes:

1. **`_roll_normal_frame` / `_roll_tenth_frame`** now use `_rolls_in_current_frame()`, which is `len(self.rolls) - frame_start_index`, instead of counting every roll after the frame start. This was the cause of the `IndexError` and the bogus "cannot roll again after a strike" errors.
2. **`_current_frame_number`** now treats a strike as a one-roll frame (frames 0–8), so consecutive strikes advance correctly.
3. **`_is_game_complete`** raises a clear `ValueError` when rolling past the end of the game.
4. **Tenth-frame fill balls** are validated: no fill ball after an open tenth frame, fill balls can't exceed 10 pins, and after `X` + non-strike the second fill ball can't exceed the remaining pins.

> Tokens: 18k sent, 1.8k received.  
> Applied edit to bowling.py  
```
============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.0.2, pluggy-1.6.0
rootdir: bowling
plugins: env-1.6.0, cov-7.0.0, anyio-4.12.1
collected 31 items

bowling_test.py .FFFFFFF.FFFFFFFFFFFFF.FFFFFFFF                          [100%]

=================================== FAILURES ===================================
________ BowlingTest.test_a_spare_followed_by_zeros_is_worth_ten_points ________

self = <bowling_test.BowlingTest testMethod=test_a_spare_followed_by_zeros_is_worth_ten_points>

    def test_a_spare_followed_by_zeros_is_worth_ten_points(self):
        rolls = [6, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:31: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d94f57d0>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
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
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d9544e50>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
___ BowlingTest.test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll ___

self = <bowling_test.BowlingTest testMethod=test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll>

    def test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll(self):
        rolls = [10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:51: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d94f5810>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once _

self = <bowling_test.BowlingTest testMethod=test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once>

    def test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 1]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:70: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d9254a90>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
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
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d947dd50>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
________________ BowlingTest.test_all_strikes_is_a_perfect_game ________________

self = <bowling_test.BowlingTest testMethod=test_all_strikes_is_a_perfect_game>

    def test_all_strikes_is_a_perfect_game(self):
        rolls = [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:97: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d94aebd0>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_____________ BowlingTest.test_an_incomplete_game_cannot_be_scored _____________

self = <bowling_test.BowlingTest testMethod=test_an_incomplete_game_cannot_be_scored>

    def test_an_incomplete_game_cannot_be_scored(self):
        rolls = [0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:165: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d9232e50>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _

self = <bowling_test.BowlingTest testMethod=test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>

    def test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:122: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d920ba90>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _

self = <bowling_test.BowlingTest testMethod=test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>

    def test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 7, 3]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:195: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d925cf10>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _

self = <bowling_test.BowlingTest testMethod=test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>

    def test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:179: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d9257650>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated _

self = <bowling_test.BowlingTest testMethod=test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated>

    def test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:187: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d91fd850>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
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
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d9208190>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
__________ BowlingTest.test_cannot_roll_after_bonus_rolls_for_strike ___________

self = <bowling_test.BowlingTest testMethod=test_cannot_roll_after_bonus_rolls_for_strike>

    def test_cannot_roll_after_bonus_rolls_for_strike(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 3, 2]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:207: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d947cd90>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_________ BowlingTest.test_cannot_roll_if_game_already_has_ten_frames __________

self = <bowling_test.BowlingTest testMethod=test_cannot_roll_if_game_already_has_ten_frames>

    def test_cannot_roll_if_game_already_has_ten_frames(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:171: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d91e6fd0>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
________ BowlingTest.test_consecutive_spares_each_get_a_one_roll_bonus _________

self = <bowling_test.BowlingTest testMethod=test_consecutive_spares_each_get_a_one_roll_bonus>

    def test_consecutive_spares_each_get_a_one_roll_bonus(self):
        rolls = [5, 5, 3, 7, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:41: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d9221110>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_______ BowlingTest.test_consecutive_strikes_each_get_the_two_roll_bonus _______

self = <bowling_test.BowlingTest testMethod=test_consecutive_strikes_each_get_the_two_roll_bonus>

    def test_consecutive_strikes_each_get_the_two_roll_bonus(self):
        rolls = [10, 10, 10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:63: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d9224a90>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points _

self = <bowling_test.BowlingTest testMethod=test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points>

    def test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 0, 1]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:85: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d947ead0>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
__ BowlingTest.test_points_scored_in_the_roll_after_a_spare_are_counted_twice __

self = <bowling_test.BowlingTest testMethod=test_points_scored_in_the_roll_after_a_spare_are_counted_twice>

    def test_points_scored_in_the_roll_after_a_spare_are_counted_twice(self):
        rolls = [6, 4, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:36: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d921b090>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus _

self = <bowling_test.BowlingTest testMethod=test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus>

    def test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus(
        self,
    ):
        rolls = [10, 5, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:58: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d921c850>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll _

self = <bowling_test.BowlingTest testMethod=test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll>

    def test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 7, 3]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:75: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d91db950>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _

self = <bowling_test.BowlingTest testMethod=test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>

    def test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:153: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d94f7610>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
________ BowlingTest.test_should_be_able_to_score_a_game_with_all_zeros ________

self = <bowling_test.BowlingTest testMethod=test_should_be_able_to_score_a_game_with_all_zeros>

    def test_should_be_able_to_score_a_game_with_all_zeros(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:21: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d9221590>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
__ BowlingTest.test_should_be_able_to_score_a_game_with_no_strikes_or_spares ___

self = <bowling_test.BowlingTest testMethod=test_should_be_able_to_score_a_game_with_no_strikes_or_spares>

    def test_should_be_able_to_score_a_game_with_no_strikes_or_spares(self):
        rolls = [3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6, 3, 6]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:26: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d9257890>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
___ BowlingTest.test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls ____

self = <bowling_test.BowlingTest testMethod=test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls>

    def test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls(self):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 10]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:80: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d91d9d10>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike _

self = <bowling_test.BowlingTest testMethod=test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike>

    def test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 6]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:145: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d92791d0>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike _

self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike>

    def test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 10, 6]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:138: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d920a250>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
_ BowlingTest.test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points _

self = <bowling_test.BowlingTest testMethod=test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points>

    def test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points(
        self,
    ):
        rolls = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 10, 5]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:130: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d91e6ad0>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
____ BowlingTest.test_two_rolls_in_a_frame_cannot_score_more_than_10_points ____

self = <bowling_test.BowlingTest testMethod=test_two_rolls_in_a_frame_cannot_score_more_than_10_points>

    def test_two_rolls_in_a_frame_cannot_score_more_than_10_points(self):
        rolls = [5]
>       game = self.roll_new_game(rolls)
               ^^^^^^^^^^^^^^^^^^^^^^^^^

bowling_test.py:114: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
bowling_test.py:16: in roll_new_game
    game.roll(roll)
bowling.py:13: in roll
    if self._is_game_complete():
       ^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:69: in _is_game_complete
    return self._current_frame_number() == 9 and self._rolls_in_current_frame() >= self._tenth_frame_rolls_needed()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
bowling.py:57: in _current_frame_number
    rolls_in_frame = 1 if self._is_strike(roll_index) else 2
                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

self = <bowling.BowlingGame object at 0x7a46d94f73d0>, roll_index = 0

    def _is_strike(self, roll_index):
>       return self.rolls[roll_index] == 10
               ^^^^^^^^^^^^^^^^^^^^^^
E       IndexError: list index out of range

bowling.py:131: IndexError
=========================== short test summary info ============================
FAILED bowling_test.py::BowlingTest::test_a_spare_followed_by_zeros_is_worth_ten_points
FAILED bowling_test.py::BowlingTest::test_a_spare_in_the_last_frame_gets_a_one_roll_bonus_that_is_counted_once
FAILED bowling_test.py::BowlingTest::test_a_strike_earns_ten_points_in_a_frame_with_a_single_roll
FAILED bowling_test.py::BowlingTest::test_a_strike_in_the_last_frame_gets_a_two_roll_bonus_that_is_counted_once
FAILED bowling_test.py::BowlingTest::test_a_strike_with_the_one_roll_bonus_after_a_spare_in_the_last_frame_does_not_get_a_bonus
FAILED bowling_test.py::BowlingTest::test_all_strikes_is_a_perfect_game - Ind...
FAILED bowling_test.py::BowlingTest::test_an_incomplete_game_cannot_be_scored
FAILED bowling_test.py::BowlingTest::test_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
FAILED bowling_test.py::BowlingTest::test_bonus_roll_for_a_spare_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_both_bonus_rolls_for_a_strike_in_the_last_frame_must_be_rolled_before_score_can_be_calculated
FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_roll_for_spare
FAILED bowling_test.py::BowlingTest::test_cannot_roll_after_bonus_rolls_for_strike
FAILED bowling_test.py::BowlingTest::test_cannot_roll_if_game_already_has_ten_frames
FAILED bowling_test.py::BowlingTest::test_consecutive_spares_each_get_a_one_roll_bonus
FAILED bowling_test.py::BowlingTest::test_consecutive_strikes_each_get_the_two_roll_bonus
FAILED bowling_test.py::BowlingTest::test_last_two_strikes_followed_by_only_last_bonus_with_non_strike_points
FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_roll_after_a_spare_are_counted_twice
FAILED bowling_test.py::BowlingTest::test_points_scored_in_the_two_rolls_after_a_strike_are_counted_twice_as_a_bonus
FAILED bowling_test.py::BowlingTest::test_rolling_a_spare_with_the_two_roll_bonus_does_not_get_a_bonus_roll
FAILED bowling_test.py::BowlingTest::test_second_bonus_roll_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_all_zeros
FAILED bowling_test.py::BowlingTest::test_should_be_able_to_score_a_game_with_no_strikes_or_spares
FAILED bowling_test.py::BowlingTest::test_strikes_with_the_two_roll_bonus_do_not_get_bonus_rolls
FAILED bowling_test.py::BowlingTest::test_the_second_bonus_rolls_after_a_strike_in_the_last_frame_cannot_be_a_strike_if_the_first_one_is_not_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_can_score_more_than_10_points_if_one_is_a_strike
FAILED bowling_test.py::BowlingTest::test_two_bonus_rolls_after_a_strike_in_the_last_frame_cannot_score_more_than_10_points
FAILED bowling_test.py::BowlingTest::test_two_rolls_in_a_frame_cannot_score_more_than_10_points
========================= 28 failed, 3 passed  =========================

```