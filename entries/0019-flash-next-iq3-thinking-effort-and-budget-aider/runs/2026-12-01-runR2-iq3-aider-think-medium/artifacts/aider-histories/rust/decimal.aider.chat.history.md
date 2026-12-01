
# aider chat started at 2026-12-01 07:23:13

> Aider v0.86.3.dev+less  
> Model: openai/local-flash-next-iq3-vulkan with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added lib.rs to the chat.  

#### # Description  
####   
#### Implement an arbitrary-precision `Decimal` class.  
####   
#### Floating point numbers are the most common representation of non-integer real numbers in computing, and they're a common standard defined by [IEEE 754](https://en.wikipedia.org/wiki/IEEE_754). They're very flexible and versatile, but they do have some limitations. Famously, in floating point arithmetic, [`0.1 + 0.2 != 0.3`](http://0.30000000000000004.com/).  
####   
#### The solution to this issue is to find another, lossless way to model arbitrary-precision non-integer reals. This may be less efficient in terms of memory or processing speed than floating point numbers; the goal is to provide exact results.  
####   
#### Despite `Decimal` being a custom type, we should still be able to treat them as numbers: the `==`, `<`, `>`, `+`, `-`, and `*` operators should all work as expected on Decimals. For expediency, you are not required to implement division, as arbitrary-precision division can very quickly get out of hand. (How do you represent arbitrary-precision `1/3`?)  
####   
#### In Rust, the way to get these operations on custom types is to implement the relevant traits for your custom object. In particular, you'll need to implement at least `PartialEq`, `PartialOrd`, `Add`, `Sub`, and `Mul`. Strictly speaking, given that the decimal numbers form a total ordering, you should also implement `Eq` and `Ord`, though those traits are not checked for by these tests.  
####   
#### # Note  
####   
#### It would be very easy to implement this exercise by using the [bigdecimal](https://crates.io/crates/bigdecimal) crate. Don't do that; implement this yourself.  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: lib.rs  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

Looking at this exercise, I need to implement an arbitrary-precision `Decimal` type in Rust with arithmetic and comparison operations. I'll represent the decimal as a signed integer value with a scale (number of decimal places), and implement the required traits.

Key design decisions:
- Store as `value: i128` (signed integer) and `scale: u32` (decimal places), so `1.23` is stored as `value=123, scale=2`
- Normalize by removing trailing zeros
- For add/sub, align scales before operating
- For mul, multiply values and add scales
- Implement `PartialEq`, `Eq`, `PartialOrd`, `Ord`, `Add`, `Sub`, `Mul`

lib.rs
```
use std::cmp::Ordering;
use std::ops::{Add, Mul, Sub};

/// Type implementing arbitrary-precision decimal arithmetic
#[derive(Debug, Clone, Copy)]
pub struct Decimal {
    value: i128,
    scale: u32,
}

impl Decimal {
    pub fn try_from(input: &str) -> Option<Decimal> {
        let input = input.trim();
        if input.is_empty() {
            return None;
        }

        let (negative, rest) = if let Some(r) = input.strip_prefix('-') {
            (true, r)
        } else if let Some(r) = input.strip_prefix('+') {
            (false, r)
        } else {
            (false, input)
        };

        // Split on '.'
        let (int_part, frac_part) = if let Some(dot_pos) = rest.find('.') {
            (&rest[..dot_pos], &rest[dot_pos + 1..])
        } else {
            (rest, "")
        };

        // Must have at least one digit somewhere
        if int_part.is_empty() && frac_part.is_empty() {
            return None;
        }

        // Validate all characters are digits
        if !int_part.chars().all(|c| c.is_ascii_digit()) {
            return None;
        }
        if !frac_part.chars().all(|c| c.is_ascii_digit()) {
            return None;
        }

        let scale = frac_part.len() as u32;

        // Combine integer and fractional parts into one number string
        let combined: String = format!("{}{}", int_part, frac_part);
        if combined.is_empty() {
            return None;
        }

        let magnitude: i128 = combined.parse().ok()?;
        let value = if negative { -magnitude } else { magnitude };

        let mut d = Decimal { value, scale };
        d.normalize();
        Some(d)
    }

    fn normalize(&mut self) {
        while self.scale > 0 && self.value % 10 == 0 {
            self.value /= 10;
            self.scale -= 1;
        }
    }

    fn align_scales(a: &mut Decimal, b: &mut Decimal) {
        let max_scale = a.scale.max(b.scale);
        let a_diff = max_scale - a.scale;
        let b_diff = max_scale - b.scale;

        for _ in 0..a_diff {
            a.value *= 10;
        }
        for _ in 0..b_diff {
            b.value *= 10;
        }
        a.scale = max_scale;
        b.scale = max_scale;
    }
}

impl PartialEq for Decimal {
    fn eq(&self, other: &Self) -> bool {
        let mut a = *self;
        let mut b = *other;
        Decimal::align_scales(&mut a, &mut b);
        a.value == b.value
    }
}

impl Eq for Decimal {}

impl PartialOrd for Decimal {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for Decimal {
    fn cmp(&self, other: &Self) -> Ordering {
        let mut a = *self;
        let mut b = *other;
        Decimal::align_scales(&mut a, &mut b);
        a.value.cmp(&b.value)
    }
}

impl Add for Decimal {
    type Output = Decimal;
    fn add(self, other: Self) -> Decimal {
        let mut a = self;
        let mut b = other;
        Decimal::align_scales(&mut a, &mut b);
        let mut result = Decimal {
            value: a.value + b.value,
            scale: a.scale,
        };
        result.normalize();
        result
    }
}

impl Sub for Decimal {
    type Output = Decimal;
    fn sub(self, other: Self) -> Decimal {
        let mut a = self;
        let mut b = other;
        Decimal::align_scales(&mut a, &mut b);
        let mut result = Decimal {
            value: a.value - b.value,
            scale: a.scale,
        };
        result.normalize();
        result
    }
}

impl Mul for Decimal {
    type Output = Decimal;
    fn mul(self, other: Self) -> Decimal {
        let mut result = Decimal {
            value: self.value * other.value,
            scale: self.scale + other.scale,
        };
        result.normalize();
        result
    }
}
```

> Tokens: 1.2k sent, 3.3k received.  
> Applied edit to lib.rs  
```
   Compiling decimal v0.1.0 (decimal)
    Finished `test` profile [unoptimized + debuginfo] target(s) 
     Running unittests src/lib.rs (target/debug/deps/decimal-3f7b18d546b93e15)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished 

     Running tests/decimal.rs (target/debug/deps/decimal-368d0cdc7f64a866)

running 44 tests
test add ... FAILED
test add_away_decimal ... ok
test add_borrow ... ok
test add_borrow_integral ... ok
test add_borrow_integral_zeroes ... ok
test add_carry_over_negative_with_fractional ... ok
test add_id ... ok
test add_carry_over_negative ... ok
test add_into_fewer_digits ... ok
test add_uneven_position ... ok
test add_vary_precision ... FAILED
test borrow_from_negative ... ok
test carry_from_rightmost_into_integer ... ok
test carry_from_rightmost_more ... ok
test carry_from_rightmost_one ... ok
test carry_into_fractional_with_digits_to_right ... ok
test carry_into_integer ... ok
test cleanup_precision ... FAILED
test eq ... FAILED
test eq_vary_sig_digits ... ok
test explicit_positive ... ok
test gt_negative_and_zero ... ok
test gt ... FAILED
test gt_positive_and_negative ... ok
test gt_positive_and_zero ... ok
test gt_varying_negative_precisions ... ok
test gt_varying_positive_precisions ... ok
test lt ... FAILED
test mul ... FAILED
test mul_id ... ok
test multiply_by_negative ... ok
test ne ... FAILED
test negatives ... ok
test simple_partial_cmp ... FAILED
test sub_away_decimal ... ok
test sub ... FAILED
test sub_borrow_integral_zeroes ... ok
test sub_borrow ... ok
test sub_carry_over_negative ... ok
test sub_borrow_integral ... ok
test sub_carry_over_negative_with_fractional ... ok
test sub_id ... ok
test sub_into_fewer_digits ... ok
test unequal_number_of_decimal_places ... ok

failures:

---- add stdout ----

thread 'add' (9826) panicked at tests/decimal.rs:7:30:
That was supposed to be a valid value
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

---- add_vary_precision stdout ----

thread 'add_vary_precision' (9836) panicked at tests/decimal.rs:7:30:
That was supposed to be a valid value

---- cleanup_precision stdout ----

thread 'cleanup_precision' (9843) panicked at tests/decimal.rs:7:30:
That was supposed to be a valid value

---- eq stdout ----

thread 'eq' (9844) panicked at tests/decimal.rs:7:30:
That was supposed to be a valid value

---- gt stdout ----

thread 'gt' (9847) panicked at tests/decimal.rs:7:30:
That was supposed to be a valid value

---- lt stdout ----

thread 'lt' (9853) panicked at tests/decimal.rs:7:30:
That was supposed to be a valid value

---- mul stdout ----

thread 'mul' (9854) panicked at tests/decimal.rs:7:30:
That was supposed to be a valid value

---- ne stdout ----

thread 'ne' (9857) panicked at tests/decimal.rs:7:30:
That was supposed to be a valid value

---- simple_partial_cmp stdout ----

thread 'simple_partial_cmp' (9859) panicked at src/lib.rs:78:13:
attempt to multiply with overflow

---- sub stdout ----

thread 'sub' (9860) panicked at tests/decimal.rs:7:30:
That was supposed to be a valid value


failures:
    add
    add_vary_precision
    cleanup_precision
    eq
    gt
    lt
    mul
    ne
    simple_partial_cmp
    sub

test result: FAILED. 34 passed; 10 failed; 0 ignored; 0 measured; 0 filtered out; finished 

error: test failed, to rerun pass `--test decimal`

```
####    Compiling decimal v0.1.0 (decimal)  
####     Finished `test` profile [unoptimized + debuginfo] target(s)   
####      Running unittests src/lib.rs (target/debug/deps/decimal-3f7b18d546b93e15)  
####   
#### running 0 tests  
####   
#### test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished   
####   
####      Running tests/decimal.rs (target/debug/deps/decimal-368d0cdc7f64a866)  
####   
#### running 44 tests  
#### test add ... FAILED  
#### test add_away_decimal ... ok  
#### test add_borrow ... ok  
#### test add_borrow_integral ... ok  
#### test add_borrow_integral_zeroes ... ok  
#### test add_carry_over_negative_with_fractional ... ok  
#### test add_id ... ok  
#### test add_carry_over_negative ... ok  
#### test add_into_fewer_digits ... ok  
#### test add_uneven_position ... ok  
#### test add_vary_precision ... FAILED  
#### test borrow_from_negative ... ok  
#### test carry_from_rightmost_into_integer ... ok  
#### test carry_from_rightmost_more ... ok  
#### test carry_from_rightmost_one ... ok  
#### test carry_into_fractional_with_digits_to_right ... ok  
#### test carry_into_integer ... ok  
#### test cleanup_precision ... FAILED  
#### test eq ... FAILED  
#### test eq_vary_sig_digits ... ok  
#### test explicit_positive ... ok  
#### test gt_negative_and_zero ... ok  
#### test gt ... FAILED  
#### test gt_positive_and_negative ... ok  
#### test gt_positive_and_zero ... ok  
#### test gt_varying_negative_precisions ... ok  
#### test gt_varying_positive_precisions ... ok  
#### test lt ... FAILED  
#### test mul ... FAILED  
#### test mul_id ... ok  
#### test multiply_by_negative ... ok  
#### test ne ... FAILED  
#### test negatives ... ok  
#### test simple_partial_cmp ... FAILED  
#### test sub_away_decimal ... ok  
#### test sub ... FAILED  
#### test sub_borrow_integral_zeroes ... ok  
#### test sub_borrow ... ok  
#### test sub_carry_over_negative ... ok  
#### test sub_borrow_integral ... ok  
#### test sub_carry_over_negative_with_fractional ... ok  
#### test sub_id ... ok  
#### test sub_into_fewer_digits ... ok  
#### test unequal_number_of_decimal_places ... ok  
####   
#### failures:  
####   
#### ---- add stdout ----  
####   
#### thread 'add' (9826) panicked at tests/decimal.rs:7:30:  
#### That was supposed to be a valid value  
#### note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace  
####   
#### ---- add_vary_precision stdout ----  
####   
#### thread 'add_vary_precision' (9836) panicked at tests/decimal.rs:7:30:  
#### That was supposed to be a valid value  
####   
#### ---- cleanup_precision stdout ----  
####   
#### thread 'cleanup_precision' (9843) panicked at tests/decimal.rs:7:30:  
#### That was supposed to be a valid value  
####   
#### ---- eq stdout ----  
####   
#### thread 'eq' (9844) panicked at tests/decimal.rs:7:30:  
#### That was supposed to be a valid value  
####   
#### ---- gt stdout ----  
####   
#### thread 'gt' (9847) panicked at tests/decimal.rs:7:30:  
#### That was supposed to be a valid value  
####   
#### ---- lt stdout ----  
####   
#### thread 'lt' (9853) panicked at tests/decimal.rs:7:30:  
#### That was supposed to be a valid value  
####   
#### ---- mul stdout ----  
####   
#### thread 'mul' (9854) panicked at tests/decimal.rs:7:30:  
#### That was supposed to be a valid value  
####   
#### ---- ne stdout ----  
####   
#### thread 'ne' (9857) panicked at tests/decimal.rs:7:30:  
#### That was supposed to be a valid value  
####   
#### ---- simple_partial_cmp stdout ----  
####   
#### thread 'simple_partial_cmp' (9859) panicked at src/lib.rs:78:13:  
#### attempt to multiply with overflow  
####   
#### ---- sub stdout ----  
####   
#### thread 'sub' (9860) panicked at tests/decimal.rs:7:30:  
#### That was supposed to be a valid value  
####   
####   
#### failures:  
####     add  
####     add_vary_precision  
####     cleanup_precision  
####     eq  
####     gt  
####     lt  
####     mul  
####     ne  
####     simple_partial_cmp  
####     sub  
####   
#### test result: FAILED. 34 passed; 10 failed; 0 ignored; 0 measured; 0 filtered out; finished   
####   
#### error: test failed, to rerun pass `--test decimal`  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in lib.rs to resolve the errors.  

Looking at the test failures, there are two main issues:

1. **"That was supposed to be a valid value"** - `i128` overflows when parsing large decimal numbers, so `try_from` returns `None`.
2. **"attempt to multiply with overflow"** - `i128` arithmetic overflows during operations.

The fundamental problem is that `i128` is not arbitrary-precision. I need to implement the decimal using a `Vec<u8>` to store individual digits, allowing truly arbitrary precision.

lib.rs
```
use std::cmp::Ordering;
use std::ops::{Add, Mul, Sub};

/// Type implementing arbitrary-precision decimal arithmetic
#[derive(Debug, Clone)]
pub struct Decimal {
    negative: bool,
    digits: Vec<u8>, // LSB first, each digit 0-9
    scale: u32,
}

impl Decimal {
    pub fn try_from(input: &str) -> Option<Decimal> {
        let input = input.trim();
        if input.is_empty() {
            return None;
        }

        let (negative, rest) = if let Some(r) = input.strip_prefix('-') {
            (true, r)
        } else if let Some(r) = input.strip_prefix('+') {
            (false, r)
        } else {
            (false, input)
        };

        let (int_part, frac_part) = if let Some(dot_pos) = rest.find('.') {
            (&rest[..dot_pos], &rest[dot_pos + 1..])
        } else {
            (rest, "")
        };

        if int_part.is_empty() && frac_part.is_empty() {
            return None;
        }

        if !int_part.chars().all(|c| c.is_ascii_digit()) {
            return None;
        }
        if !frac_part.chars().all(|c| c.is_ascii_digit()) {
            return None;
        }

        let scale = frac_part.len() as u32;

        // Store digits LSB first: fractional part reversed, then integer part reversed
        let mut digits = Vec::new();
        for c in frac_part.chars().rev() {
            digits.push(c as u8 - b'0');
        }
        for c in int_part.chars().rev() {
            digits.push(c as u8 - b'0');
        }

        if digits.is_empty() {
            return None;
        }

        let mut d = Decimal { negative, digits, scale };
        d.normalize();
        Some(d)
    }

    fn normalize(&mut self) {
        // Remove leading zeros from the fractional part (which are at the front in LSB-first)
        while self.scale > 0 && self.digits.len() > 1 && self.digits[0] == 0 {
            self.digits.remove(0);
            self.scale -= 1;
        }
        // Remove leading zeros from the integer part (which are at the back in LSB-first)
        while self.digits.len() > 1 && *self.digits.last().unwrap() == 0 {
            self.digits.pop();
        }
        // If zero, ensure it's positive
        if self.digits.len() == 1 && self.digits[0] == 0 {
            self.negative = false;
            self.scale = 0;
        }
    }

    fn is_zero(&self) -> bool {
        self.digits.len() == 1 && self.digits[0] == 0
    }

    fn add_magnitudes(a: &[u8], b: &[u8]) -> Vec<u8> {
        let mut result = Vec::new();
        let mut carry: u8 = 0;
        let max_len = a.len().max(b.len());
        for i in 0..max_len {
            let da = if i < a.len() { a[i] } else { 0 };
            let db = if i < b.len() { b[i] } else { 0 };
            let sum = da + db + carry;
            result.push(sum % 10);
            carry = sum / 10;
        }
        if carry > 0 {
            result.push(carry);
        }
        result
    }

    fn sub_magnitudes(a: &[u8], b: &[u8]) -> Vec<u8> {
        // Assumes magnitude of a >= magnitude of b
        let mut result = Vec::new();
        let mut borrow: i8 = 0;
        for i in 0..a.len() {
            let db = if i < b.len() { b[i] } else { 0 };
            let mut diff = a[i] as i8 - db as i8 - borrow;
            if diff < 0 {
                diff += 10;
                borrow = 1;
            } else {
                borrow = 0;
            }
            result.push(diff as u8);
        }
        // Remove leading zeros (trailing in vec)
        while result.len() > 1 && *result.last().unwrap() == 0 {
            result.pop();
        }
        result
    }

    fn cmp_magnitudes(a: &[u8], b: &[u8]) -> Ordering {
        let max_len = a.len().max(b.len());
        for i in (0..max_len).rev() {
            let da = if i < a.len() { a[i] } else { 0 };
            let db = if i < b.len() { b[i] } else { 0 };
            match da.cmp(&db) {
                Ordering::Equal => continue,
                ord => return ord,
            }
        }
        Ordering::Equal
    }

    fn align_scales(a: &mut Decimal, b: &mut Decimal) {
        let max_scale = a.scale.max(b.scale);
        let a_pad = max_scale - a.scale;
        let b_pad = max_scale - b.scale;
        for _ in 0..a_pad {
            a.digits.insert(0, 0);
        }
        for _ in 0..b_pad {
            b.digits.insert(0, 0);
        }
        a.scale = max_scale;
        b.scale = max_scale;
    }
}

impl PartialEq for Decimal {
    fn eq(&self, other: &Self) -> bool {
        if self.is_zero() && other.is_zero() {
            return true;
        }
        if self.negative != other.negative {
            return false;
        }
        let mut a = self.clone();
        let mut b = other.clone();
        Decimal::align_scales(&mut a, &mut b);
        a.digits == b.digits
    }
}

impl Eq for Decimal {}

impl PartialOrd for Decimal {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for Decimal {
    fn cmp(&self, other: &Self) -> Ordering {
        let a_zero = self.is_zero();
        let b_zero = other.is_zero();

        if a_zero && b_zero {
            return Ordering::Equal;
        }

        if self.negative && !other.negative {
            if a_zero {
                return Ordering::Greater;
            }
            return Ordering::Less;
        }
        if !self.negative && other.negative {
            if b_zero {
                return Ordering::Less;
            }
            return Ordering::Greater;
        }

        // Same sign (or one is zero handled above)
        let mut a = self.clone();
        let mut b = other.clone();
        Decimal::align_scales(&mut a, &mut b);
        let ord = Decimal::cmp_magnitudes(&a.digits, &b.digits);
        if self.negative {
            ord.reverse()
        } else {
            ord
        }
    }
}

impl Add for Decimal {
    type Output = Decimal;
    fn add(self, other: Self) -> Decimal {
        let mut a = self;
        let mut b = other;
        Decimal::align_scales(&mut a, &mut b);

        let mut result = if a.negative == b.negative {
            let digits = Decimal::add_magnitudes(&a.digits, &b.digits);
            Decimal { negative: a.negative, digits, scale: a.scale }
        } else {
            match Decimal::cmp_magnitudes(&a.digits, &b.digits) {
                Ordering::Greater | Ordering::Equal => {
                    let digits = Decimal::sub_magnitudes(&a.digits, &b.digits);
                    Decimal { negative: a.negative, digits, scale: a.scale }
                }
                Ordering::Less => {
                    let digits = Decimal::sub_magnitudes(&b.digits, &a.digits);
                    Decimal { negative: b.negative, digits, scale: a.scale }
                }
            }
        };
        result.normalize();
        result
    }
}

impl Sub for Decimal {
    type Output = Decimal;
    fn sub(self, other: Self) -> Decimal {
        let mut neg_other = other;
        if !neg_other.is_zero() {
            neg_other.negative = !neg_other.negative;
        }
        self + neg_other
    }
}

impl Mul for Decimal {
    type Output = Decimal;
    fn mul(self, other: Self) -> Decimal {
        let scale = self.scale + other.scale;
        let negative = self.negative != other.negative;

        let mut result = vec![0u8; self.digits.len() + other.digits.len()];
        for i in 0..self.digits.len() {
            let mut carry: u16 = 0;
            for j in 0..other.digits.len() {
                let product = self.digits[i] as u16 * other.digits[j] as u16
                    + result[i + j] as u16
                    + carry;
                result[i + j] = (product % 10) as u8;
                carry = product / 10;
            }
            let mut pos = i + other.digits.len();
            while carry > 0 {
                let sum = result[pos] as u16 + carry;
                result[pos] = (sum % 10) as u8;
                carry = sum / 10;
                pos += 1;
            }
        }

        // Remove leading zeros (trailing in vec)
        while result.len() > 1 && *result.last().unwrap() == 0 {
            result.pop();
        }

        let mut d = Decimal { negative, digits: result, scale };
        d.normalize();
        d
    }
}
```

> Tokens: 4.5k sent, 8.0k received.  
> Applied edit to lib.rs  
```
   Compiling decimal v0.1.0 (decimal)
    Finished `test` profile [unoptimized + debuginfo] target(s) 
     Running unittests src/lib.rs (target/debug/deps/decimal-3f7b18d546b93e15)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished 

     Running tests/decimal.rs (target/debug/deps/decimal-368d0cdc7f64a866)

running 44 tests
test add ... ok
test add_away_decimal ... ok
test add_borrow ... ok
test add_borrow_integral ... ok
test add_carry_over_negative_with_fractional ... ok
test add_borrow_integral_zeroes ... ok
test add_carry_over_negative ... ok
test add_id ... ok
test add_into_fewer_digits ... ok
test add_uneven_position ... ok
test add_vary_precision ... ok
test borrow_from_negative ... ok
test carry_from_rightmost_into_integer ... ok
test carry_from_rightmost_more ... ok
test carry_from_rightmost_one ... ok
test carry_into_integer ... ok
test carry_into_fractional_with_digits_to_right ... ok
test cleanup_precision ... ok
test eq ... ok
test explicit_positive ... ok
test eq_vary_sig_digits ... ok
test gt_negative_and_zero ... ok
test gt_positive_and_negative ... ok
test gt ... ok
test gt_positive_and_zero ... ok
test gt_varying_negative_precisions ... ok
test gt_varying_positive_precisions ... ok
test multiply_by_negative ... ok
test mul_id ... ok
test mul ... ok
test negatives ... ok
test ne ... ok
test simple_partial_cmp ... ok
test sub_away_decimal ... ok
test lt ... ok
test sub ... ok
test sub_borrow ... ok
test sub_carry_over_negative ... ok
test sub_borrow_integral ... ok
test sub_carry_over_negative_with_fractional ... ok
test sub_id ... ok
test sub_into_fewer_digits ... ok
test unequal_number_of_decimal_places ... ok
test sub_borrow_integral_zeroes ... ok

test result: ok. 44 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished 

   Doc-tests decimal

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished 


```