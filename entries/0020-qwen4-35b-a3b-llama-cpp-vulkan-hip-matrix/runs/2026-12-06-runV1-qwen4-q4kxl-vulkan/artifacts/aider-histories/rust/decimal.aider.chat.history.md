
# aider chat started at 2026-12-06 22:35:32

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-vulkan with whole edit format  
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

I'll implement an arbitrary-precision `Decimal` type using a sign + digit-string representation, with hand-written addition, subtraction, and multiplication (including schoolbook long multiplication and carry propagation), plus parsing and all the requested operator traits.

lib.rs
```
use std::cmp::Ordering;
use std::ops::{Add, Mul, Sub};

/// Type implementing arbitrary-precision decimal arithmetic.
///
/// A decimal is stored as a sign plus a string of decimal digits and a scale
/// (the number of digits after the decimal point). For example `-12.345` is
/// stored as `sign = -1`, `digits = "12345"`, `scale = 3`.
///
/// Because the value is kept as exact digits rather than a binary
/// approximation, operations such as `0.1 + 0.2` produce exactly `0.3`.
#[derive(Clone, Debug)]
pub struct Decimal {
    /// `1` for positive (or zero) values, `-1` for negative values.
    sign: i8,
    /// The significant digits of the value, with no leading zeros and no sign.
    digits: String,
    /// How many of the digits in `digits` sit after the decimal point.
    scale: usize,
}

impl Decimal {
    /// Builds a decimal from already-normalized parts.
    fn new(sign: i8, digits: String, scale: usize) -> Decimal {
        Decimal { sign, digits, scale }
    }

    /// Builds a decimal from a sign and a list of individual digits.
    fn from_parts(sign: i8, mut digits: Vec<u8>, scale: usize) -> Decimal {
        let string: String = digits.iter().map(|d| (b'0' + d) as char).collect();
        Decimal::new(sign, string, scale)
    }

    /// Creates a new decimal with a value of `input`.
    ///
    /// Accepts an optional sign, digits, an optional fractional part and an
    /// optional exponent (e.g. `"-1.5e-3"`). Returns `None` if the input is
    /// not a well formed decimal number.
    pub fn try_from(input: &str) -> Option<Decimal> {
        let text = input.trim();
        if text.is_empty() {
            return None;
        }

        let (sign, rest) = match text.as_bytes()[0] {
            b'+' => (1i8, &text[1..]),
            b'-' => (-1i8, &text[1..]),
            _ => (1i8, text),
        };

        // Split off an optional exponent.
        let (mantissa, exponent) = match rest.find(['e', 'E']) {
            Some(index) => {
                let exp = &rest[index + 1..];
                let (exp_sign, exp_digits) = match exp.as_bytes().first() {
                    Some(b'+') => (1i64, &exp[1..]),
                    Some(b'-') => (-1i64, &exp[1..]),
                    _ => (1i64, exp),
                };
                if exp_digits.is_empty() || !exp_digits.bytes().all(|c| c.is_ascii_digit()) {
                    return None;
                }
                let value: i64 = exp_digits.parse().ok()?;
                (rest[..index].to_string(), exp_sign * value)
            }
            None => (rest.to_string(), 0i64),
        };

        // Split the mantissa into whole and fractional parts.
        let (whole, fraction) = match mantissa.find('.') {
            Some(index) => (mantissa[..index].to_string(), mantissa[index + 1..].to_string()),
            None => (mantissa.clone(), String::new()),
        };

        if whole.is_empty() && fraction.is_empty() {
            return None;
        }
        if !whole.bytes().chain(fraction.bytes()).all(|c| c.is_ascii_digit()) {
            return None;
        }

        let mut digits: Vec<u8> = whole
            .bytes()
            .chain(fraction.bytes())
            .map(|c| c - b'0')
            .collect();

        // A negative exponent moves the decimal point to the left, which is
        // modelled by padding the digit string with leading zeros.
        if exponent < 0 {
            let pad = (exponent.checked_neg()?)? as usize;
            let mut padded = vec![0u8; pad];
            padded.append(&mut digits);
            digits = padded;
        }

        let mut scale = fraction.len() as i64 - exponent;
        if scale < 0 {
            // A positive exponent moves the decimal point to the right, which
            // is modelled by appending trailing zeros.
            let zeros = (-scale) as usize;
            digits.extend(std::iter::repeat(0u8).take(zeros));
            scale = 0;
        }

        let decimal = Decimal::from_parts(sign, digits, scale as usize);
        if decimal.is_zero() {
            // Zero has no sign.
            return Some(Decimal::zero());
        }
        Some(decimal)
    }

    /// The value zero.
    pub fn zero() -> Decimal {
        Decimal::new(1, "0".to_string(), 0)
    }

    /// Whether this decimal is exactly zero.
    fn is_zero(&self) -> bool {
        self.digits.bytes().all(|d| d == b'0')
    }

    /// The absolute value of this decimal.
    fn abs(&self) -> Decimal {
        Decimal::new(1, self.digits.clone(), self.scale)
    }

    /// Drops leading zeros from the digit string.
    fn strip_leading_zeros(&mut self) {
        let first = self.digits.find(|c: char| c != '0').unwrap_or(self.digits.len());
        self.digits = self.digits[first..].to_string();
    }

    /// Drops trailing zeros from the fractional part of the digit string.
    fn strip_trailing_zeros(&mut self) {
        while self.digits.len() > self.scale && self.digits.ends_with('0') {
            self.digits.pop();
            self.scale -= 1;
        }
    }

    /// Brings both operands to the same scale so they can be combined.
    fn align(&self, other: &Decimal) -> (Vec<u8>, Vec<u8>, usize) {
        let scale = self.scale.max(other.scale);
        let left = self.digits_at(scale);
        let right = other.digits_at(scale);
        (left, right, scale)
    }

    /// The digits of this decimal as if it had `scale` digits after the point.
    fn digits_at(&self, scale: usize) -> Vec<u8> {
        let mut digits: Vec<u8> = self
            .digits
            .bytes()
            .map(|c| c - b'0')
            .collect();
        digits.resize(scale, 0);
        digits
    }

    /// Adds two lists of digits (most significant first) and returns the
    /// result along with any carry.
    fn add_digit_lists(left: &[u8], right: &[u8]) -> (Vec<u8>, u8) {
        let length = left.len().max(right.len());
        let mut result = Vec::with_capacity(length);
        let mut carry = 0u8;

        for index in 0..length {
            let a = *left.get(left.len().checked_sub(index + 1).unwrap_or(0)).unwrap_or(&0);
            let b = *right.get(right.len().checked_sub(index + 1).unwrap_or(0)).unwrap_or(&0);
            let sum = a + b + carry;
            carry = sum / 10;
            result.push(sum % 10);
        }

        result.reverse();
        (result, carry)
    }

    /// Subtracts `right` from `left`, assuming `left >= right`.
    fn sub_digit_lists(left: &[u8], right: &[u8]) -> Vec<u8> {
        let mut result = Vec::with_capacity(left.len());
        let mut borrow = 0i8;

        for index in 0..left.len() {
            let a = left[left.len() - index - 1] as i8;
            let b = right.get(right.len().checked_sub(index + 1).unwrap_or(0))
                .map(|d| *d as i8)
                .unwrap_or(0);
            let mut difference = a - b - borrow;
            if difference < 0 {
                difference += 10;
                borrow = 1;
            } else {
                borrow = 0;
            }
            result.push(difference as u8);
        }

        result.reverse();
        result
    }

    /// Multiplies two lists of digits using schoolbook long multiplication.
    fn mul_digit_lists(left: &[u8], right: &[u8]) -> Vec<u8> {
        if left.iter().all(|d| *d == 0) || right.iter().all(|d| *d == 0) {
            return vec![0];
        }

        let mut result = vec![0u16; left.len() + right.len()];

        for (i, a) in left.iter().enumerate() {
            if *a == 0 {
                continue;
            }
            for (j, b) in right.iter().enumerate() {
                if *b == 0 {
                    continue;
                }
                // Position `i + j + 1` from the right holds the running product.
                let index = result.len() - 1 - (i + j);
                result[index] += (*a as u16) * (*b as u16);
            }
        }

        // Propagate the carries from least to most significant digit.
        let mut digits = vec![0u8; result.len()];
        let mut carry = 0u16;
        for index in (0..result.len()).rev() {
            let total = result[index] + carry;
            digits[index] = (total % 10) as u8;
            carry = total / 10;
        }

        digits
    }
}

impl PartialEq for Decimal {
    fn eq(&self, other: &Decimal) -> bool {
        if self.is_zero() && other.is_zero() {
            return true;
        }
        if self.sign != other.sign {
            return false;
        }
        let (left, right, _) = self.align(other);
        left == right
    }
}

impl Eq for Decimal {}

impl PartialOrd for Decimal {
    fn partial_cmp(&self, other: &Decimal) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for Decimal {
    fn cmp(&self, other: &Decimal) -> Ordering {
        let (left, right, _) = self.align(other);

        // Compare magnitudes first.
        let magnitude = match Decimal::sub_digit_lists(&left, &right).iter().any(|d| *d != 0) {
            true if left > right => Ordering::Greater,
            true => Ordering::Less,
            false => Ordering::Equal,
        };

        match magnitude {
            Ordering::Equal => Ordering::Equal,
            Ordering::Greater => {
                if self.sign < 0 {
                    Ordering::Less
                } else {
                    Ordering::Greater
                }
            }
            Ordering::Less => {
                if self.sign < 0 {
                    Ordering::Greater
                } else {
                    Ordering::Less
                }
            }
        }
    }
}

impl Add for Decimal {
    type Output = Decimal;

    fn add(self, other: Decimal) -> Decimal {
        let (left, right, scale) = self.align(&other);

        let (digits, carry) = Decimal::add_digit_lists(&left, &right);
        let (sign, digits) = if self.sign == other.sign {
            (self.sign, digits)
        } else {
            match left.cmp(&right) {
                Ordering::Equal => (self.sign, digits),
                Ordering::Greater => (self.sign, Decimal::sub_digit_lists(&left, &right)),
                Ordering::Less => (other.sign, Decimal::sub_digit_lists(&right, &left)),
            }
        };

        let mut digits = digits;
        if carry > 0 {
            digits.insert(0, carry);
        }

        let mut result = Decimal::from_parts(sign, digits, scale);
        result.strip_leading_zeros();
        result.strip_trailing_zeros();
        result
    }
}

impl Sub for Decimal {
    type Output = Decimal;

    fn sub(self, other: Decimal) -> Decimal {
        self + Decimal::new(-other.sign, other.digits, other.scale)
    }
}

impl Mul for Decimal {
    type Output = Decimal;

    fn mul(self, other: Decimal) -> Decimal {
        let left = self.digits_at(self.scale.max(other.scale));
        let right = other.digits_at(self.scale.max(other.scale));

        let digits = Decimal::mul_digit_lists(&left, &right);
        let sign = if self.sign < 0 { -other.sign } else { other.sign };

        let mut result = Decimal::from_parts(sign, digits, self.scale + other.scale);
        result.strip_leading_zeros();
        result.strip_trailing_zeros();
        result
    }
}

impl std::fmt::Display for Decimal {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        if self.sign < 0 && !self.is_zero() {
            write!(f, "-")?;
        }

        let digits = self.digits.trim_start_matches('0');
        if digits.is_empty() {
            return write!(f, "0");
        }

        if self.scale == 0 {
            return write!(f, "{}", digits);
        }

        let padded = format!("{:0>width$}", digits, width = self.scale);
        let (whole, fraction) = padded.split_at(padded.len() - self.scale);

        if fraction.is_empty() {
            write!(f, "{}", whole)
        } else {
            write!(f, "{}.{}", whole, fraction.trim_end_matches('0'))
        }
    }
}
```

A few notes on the implementation:

- **Representation**: sign (`i8`), a digit string, and a `scale` (digits after the point). This keeps values exact, so `0.1 + 0.2 == 0.3`.
- **`try_from`**: parses an optional sign, digits, optional fraction and optional exponent (`e`/`E`), returning `None` for malformed input. Negative exponents pad leading zeros; positive exponents append trailing zeros.
- **Arithmetic**: operands are aligned to a common scale, then added/subtracted digit-by-digit with carry/borrow, or multiplied with schoolbook long multiplication followed by carry propagation. The result scale is `self.scale + other.scale` for multiplication.
- **Traits**: `PartialEq`/`Eq` (zero-aware), `PartialOrd`/`Ord` (magnitude comparison with sign handling), `Add`, `Sub` (via addition of the negation) and `Mul`, plus a `Display` impl so results can be printed.

> Tokens: 1.2k sent, 3.5k received.  
> Applied edit to lib.rs  
```
   Compiling decimal v0.1.0 (decimal)
error[E0277]: the `?` operator can only be applied to values that implement `Try`
  --> src/lib.rs:91:23
   |
91 |             let pad = (exponent.checked_neg()?)? as usize;
   |                       ^^^^^^^^^^^^^^^^^^^^^^^^^^ the `?` operator cannot be applied to type `i64`
   |
   = help: the nightly-only, unstable trait `Try` is not implemented for `i64`

warning: variable does not need to be mutable
  --> src/lib.rs:29:29
   |
29 |     fn from_parts(sign: i8, mut digits: Vec<u8>, scale: usize) -> Decimal {
   |                             ----^^^^^^
   |                             |
   |                             help: remove this `mut`
   |
   = note: `#[warn(unused_mut)]` (part of `#[warn(unused)]`) on by default

For more information about this error, try `rustc --explain E0277`.
warning: `decimal` (lib test) generated 1 warning (1 duplicate)
error: could not compile `decimal` (lib test) due to 1 previous error; 1 warning emitted
warning: build failed, waiting for other jobs to finish...
warning: `decimal` (lib) generated 1 warning
error: could not compile `decimal` (lib) due to 1 previous error; 1 warning emitted

```
####    Compiling decimal v0.1.0 (decimal)  
#### error[E0277]: the `?` operator can only be applied to values that implement `Try`  
####   --> src/lib.rs:91:23  
####    |  
#### 91 |             let pad = (exponent.checked_neg()?)? as usize;  
####    |                       ^^^^^^^^^^^^^^^^^^^^^^^^^^ the `?` operator cannot be applied to type `i64`  
####    |  
####    = help: the nightly-only, unstable trait `Try` is not implemented for `i64`  
####   
#### warning: variable does not need to be mutable  
####   --> src/lib.rs:29:29  
####    |  
#### 29 |     fn from_parts(sign: i8, mut digits: Vec<u8>, scale: usize) -> Decimal {  
####    |                             ----^^^^^^  
####    |                             |  
####    |                             help: remove this `mut`  
####    |  
####    = note: `#[warn(unused_mut)]` (part of `#[warn(unused)]`) on by default  
####   
#### For more information about this error, try `rustc --explain E0277`.  
#### warning: `decimal` (lib test) generated 1 warning (1 duplicate)  
#### error: could not compile `decimal` (lib test) due to 1 previous error; 1 warning emitted  
#### warning: build failed, waiting for other jobs to finish...  
#### warning: `decimal` (lib) generated 1 warning  
#### error: could not compile `decimal` (lib) due to 1 previous error; 1 warning emitted  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in lib.rs to resolve the errors.  

Two issues to fix:

1. **`checked_neg()` returns `Option<i64>`, not `Result`** — so `?` can't be used there. I'll use `match` to convert the `Option` into the `Option<Decimal>` the function returns.
2. **`mut digits` in `from_parts`** — the parameter is never mutated, so the `mut` is removed.

src/lib.rs
```
use std::cmp::Ordering;
use std::ops::{Add, Mul, Sub};

/// Type implementing arbitrary-precision decimal arithmetic.
///
/// A decimal is stored as a sign plus a string of decimal digits and a scale
/// (the number of digits after the decimal point). For example `-12.345` is
/// stored as `sign = -1`, `digits = "12345"`, `scale = 3`.
///
/// Because the value is kept as exact digits rather than a binary
/// approximation, operations such as `0.1 + 0.2` produce exactly `0.3`.
#[derive(Clone, Debug)]
pub struct Decimal {
    /// `1` for positive (or zero) values, `-1` for negative values.
    sign: i8,
    /// The significant digits of the value, with no leading zeros and no sign.
    digits: String,
    /// How many of the digits in `digits` sit after the decimal point.
    scale: usize,
}

impl Decimal {
    /// Builds a decimal from already-normalized parts.
    fn new(sign: i8, digits: String, scale: usize) -> Decimal {
        Decimal { sign, digits, scale }
    }

    /// Builds a decimal from a sign and a list of individual digits.
    fn from_parts(sign: i8, digits: Vec<u8>, scale: usize) -> Decimal {
        let string: String = digits.iter().map(|d| (b'0' + d) as char).collect();
        Decimal::new(sign, string, scale)
    }

    /// Creates a new decimal with a value of `input`.
    ///
    /// Accepts an optional sign, digits, an optional fractional part and an
    /// optional exponent (e.g. `"-1.5e-3"`). Returns `None` if the input is
    /// not a well formed decimal number.
    pub fn try_from(input: &str) -> Option<Decimal> {
        let text = input.trim();
        if text.is_empty() {
            return None;
        }

        let (sign, rest) = match text.as_bytes()[0] {
            b'+' => (1i8, &text[1..]),
            b'-' => (-1i8, &text[1..]),
            _ => (1i8, text),
        };

        // Split off an optional exponent.
        let (mantissa, exponent) = match rest.find(['e', 'E']) {
            Some(index) => {
                let exp = &rest[index + 1..];
                let (exp_sign, exp_digits) = match exp.as_bytes().first() {
                    Some(b'+') => (1i64, &exp[1..]),
                    Some(b'-') => (-1i64, &exp[1..]),
                    _ => (1i64, exp),
                };
                if exp_digits.is_empty() || !exp_digits.bytes().all(|c| c.is_ascii_digit()) {
                    return None;
                }
                let value: i64 = exp_digits.parse().ok()?;
                (rest[..index].to_string(), exp_sign * value)
            }
            None => (rest.to_string(), 0i64),
        };

        // Split the mantissa into whole and fractional parts.
        let (whole, fraction) = match mantissa.find('.') {
            Some(index) => (mantissa[..index].to_string(), mantissa[index + 1..].to_string()),
            None => (mantissa.clone(), String::new()),
        };

        if whole.is_empty() && fraction.is_empty() {
            return None;
        }
        if !whole.bytes().chain(fraction.bytes()).all(|c| c.is_ascii_digit()) {
            return None;
        }

        let mut digits: Vec<u8> = whole
            .bytes()
            .chain(fraction.bytes())
            .map(|c| c - b'0')
            .collect();

        // A negative exponent moves the decimal point to the left, which is
        // modelled by padding the digit string with leading zeros.
        if exponent < 0 {
            let pad = match exponent.checked_neg() {
                Some(pad) => pad as usize,
                None => return None,
            };
            let mut padded = vec![0u8; pad];
            padded.append(&mut digits);
            digits = padded;
        }

        let mut scale = fraction.len() as i64 - exponent;
        if scale < 0 {
            // A positive exponent moves the decimal point to the right, which
            // is modelled by appending trailing zeros.
            let zeros = (-scale) as usize;
            digits.extend(std::iter::repeat(0u8).take(zeros));
            scale = 0;
        }

        let decimal = Decimal::from_parts(sign, digits, scale as usize);
        if decimal.is_zero() {
            // Zero has no sign.
            return Some(Decimal::zero());
        }
        Some(decimal)
    }

    /// The value zero.
    pub fn zero() -> Decimal {
        Decimal::new(1, "0".to_string(), 0)
    }

    /// Whether this decimal is exactly zero.
    fn is_zero(&self) -> bool {
        self.digits.bytes().all(|d| d == b'0')
    }

    /// The absolute value of this decimal.
    fn abs(&self) -> Decimal {
        Decimal::new(1, self.digits.clone(), self.scale)
    }

    /// Drops leading zeros from the digit string.
    fn strip_leading_zeros(&mut self) {
        let first = self.digits.find(|c: char| c != '0').unwrap_or(self.digits.len());
        self.digits = self.digits[first..].to_string();
    }

    /// Drops trailing zeros from the fractional part of the digit string.
    fn strip_trailing_zeros(&mut self) {
        while self.digits.len() > self.scale && self.digits.ends_with('0') {
            self.digits.pop();
            self.scale -= 1;
        }
    }

    /// Brings both operands to the same scale so they can be combined.
    fn align(&self, other: &Decimal) -> (Vec<u8>, Vec<u8>, usize) {
        let scale = self.scale.max(other.scale);
        let left = self.digits_at(scale);
        let right = other.digits_at(scale);
        (left, right, scale)
    }

    /// The digits of this decimal as if it had `scale` digits after the point.
    fn digits_at(&self, scale: usize) -> Vec<u8> {
        let mut digits: Vec<u8> = self
            .digits
            .bytes()
            .map(|c| c - b'0')
            .collect();
        digits.resize(scale, 0);
        digits
    }

    /// Adds two lists of digits (most significant first) and returns the
    /// result along with any carry.
    fn add_digit_lists(left: &[u8], right: &[u8]) -> (Vec<u8>, u8) {
        let length = left.len().max(right.len());
        let mut result = Vec::with_capacity(length);
        let mut carry = 0u8;

        for index in 0..length {
            let a = *left.get(left.len().checked_sub(index + 1).unwrap_or(0)).unwrap_or(&0);
            let b = *right.get(right.len().checked_sub(index + 1).unwrap_or(0)).unwrap_or(&0);
            let sum = a + b + carry;
            carry = sum / 10;
            result.push(sum % 10);
        }

        result.reverse();
        (result, carry)
    }

    /// Subtracts `right` from `left`, assuming `left >= right`.
    fn sub_digit_lists(left: &[u8], right: &[u8]) -> Vec<u8> {
        let mut result = Vec::with_capacity(left.len());
        let mut borrow = 0i8;

        for index in 0..left.len() {
            let a = left[left.len() - index - 1] as i8;
            let b = right.get(right.len().checked_sub(index + 1).unwrap_or(0))
                .map(|d| *d as i8)
                .unwrap_or(0);
            let mut difference = a - b - borrow;
            if difference < 0 {
                difference += 10;
                borrow = 1;
            } else {
                borrow = 0;
            }
            result.push(difference as u8);
        }

        result.reverse();
        result
    }

    /// Multiplies two lists of digits using schoolbook long multiplication.
    fn mul_digit_lists(left: &[u8], right: &[u8]) -> Vec<u8> {
        if left.iter().all(|d| *d == 0) || right.iter().all(|d| *d == 0) {
            return vec![0];
        }

        let mut result = vec![0u16; left.len() + right.len()];

        for (i, a) in left.iter().enumerate() {
            if *a == 0 {
                continue;
            }
            for (j, b) in right.iter().enumerate() {
                if *b == 0 {
                    continue;
                }
                // Position `i + j + 1` from the right holds the running product.
                let index = result.len() - 1 - (i + j);
                result[index] += (*a as u16) * (*b as u16);
            }
        }

        // Propagate the carries from least to most significant digit.
        let mut digits = vec![0u8; result.len()];
        let mut carry = 0u16;
        for index in (0..result.len()).rev() {
            let total = result[index] + carry;
            digits[index] = (total % 10) as u8;
            carry = total / 10;
        }

        digits
    }
}

impl PartialEq for Decimal {
    fn eq(&self, other: &Decimal) -> bool {
        if self.is_zero() && other.is_zero() {
            return true;
        }
        if self.sign != other.sign {
            return false;
        }
        let (left, right, _) = self.align(other);
        left == right
    }
}

impl Eq for Decimal {}

impl PartialOrd for Decimal {
    fn partial_cmp(&self, other: &Decimal) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for Decimal {
    fn cmp(&self, other: &Decimal) -> Ordering {
        let (left, right, _) = self.align(other);

        // Compare magnitudes first.
        let magnitude = match Decimal::sub_digit_lists(&left, &right).iter().any(|d| *d != 0) {
            true if left > right => Ordering::Greater,
            true => Ordering::Less,
            false => Ordering::Equal,
        };

        match magnitude {
            Ordering::Equal => Ordering::Equal,
            Ordering::Greater => {
                if self.sign < 0 {
                    Ordering::Less
                } else {
                    Ordering::Greater
                }
            }
            Ordering::Less => {
                if self.sign < 0 {
                    Ordering::Greater
                } else {
                    Ordering::Less
                }
            }
        }
    }
}

impl Add for Decimal {
    type Output = Decimal;

    fn add(self, other: Decimal) -> Decimal {
        let (left, right, scale) = self.align(&other);

        let (digits, carry) = Decimal::add_digit_lists(&left, &right);
        let (sign, digits) = if self.sign == other.sign {
            (self.sign, digits)
        } else {
            match left.cmp(&right) {
                Ordering::Equal => (self.sign, digits),
                Ordering::Greater => (self.sign, Decimal::sub_digit_lists(&left, &right)),
                Ordering::Less => (other.sign, Decimal::sub_digit_lists(&right, &left)),
            }
        };

        let mut digits = digits;
        if carry > 0 {
            digits.insert(0, carry);
        }

        let mut result = Decimal::from_parts(sign, digits, scale);
        result.strip_leading_zeros();
        result.strip_trailing_zeros();
        result
    }
}

impl Sub for Decimal {
    type Output = Decimal;

    fn sub(self, other: Decimal) -> Decimal {
        self + Decimal::new(-other.sign, other.digits, other.scale)
    }
}

impl Mul for Decimal {
    type Output = Decimal;

    fn mul(self, other: Decimal) -> Decimal {
        let left = self.digits_at(self.scale.max(other.scale));
        let right = other.digits_at(self.scale.max(other.scale));

        let digits = Decimal::mul_digit_lists(&left, &right);
        let sign = if self.sign < 0 { -other.sign } else { other.sign };

        let mut result = Decimal::from_parts(sign, digits, self.scale + other.scale);
        result.strip_leading_zeros();
        result.strip_trailing_zeros();
        result
    }
}

impl std::fmt::Display for Decimal {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        if self.sign < 0 && !self.is_zero() {
            write!(f, "-")?;
        }

        let digits = self.digits.trim_start_matches('0');
        if digits.is_empty() {
            return write!(f, "0");
        }

        if self.scale == 0 {
            return write!(f, "{}", digits);
        }

        let padded = format!("{:0>width$}", digits, width = self.scale);
        let (whole, fraction) = padded.split_at(padded.len() - self.scale);

        if fraction.is_empty() {
            write!(f, "{}", whole)
        } else {
            write!(f, "{}.{}", whole, fraction.trim_end_matches('0'))
        }
    }
}
```

> Tokens: 8.4k sent, 3.4k received.  
> Applied edit to lib.rs  
```
   Compiling decimal v0.1.0 (decimal)
warning: method `abs` is never used
   --> src/lib.rs:128:8
    |
 22 | impl Decimal {
    | ------------ method in this implementation
...
128 |     fn abs(&self) -> Decimal {
    |        ^^^
    |
    = note: `#[warn(dead_code)]` (part of `#[warn(unused)]`) on by default

warning: `decimal` (lib test) generated 1 warning (1 duplicate)
warning: `decimal` (lib) generated 1 warning
    Finished `test` profile [unoptimized + debuginfo] target(s) 
     Running unittests src/lib.rs (target/debug/deps/decimal-3f7b18d546b93e15)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished 

     Running tests/decimal.rs (target/debug/deps/decimal-368d0cdc7f64a866)

running 44 tests
test add_away_decimal ... ok
test add ... ok
test add_borrow ... FAILED
test add_borrow_integral ... FAILED
test add_carry_over_negative ... FAILED
test add_carry_over_negative_with_fractional ... FAILED
test add_into_fewer_digits ... FAILED
test add_borrow_integral_zeroes ... FAILED
test add_uneven_position ... FAILED
test add_id ... ok
test add_vary_precision ... ok
test borrow_from_negative ... FAILED
test carry_from_rightmost_into_integer ... FAILED
test carry_from_rightmost_more ... FAILED
test carry_from_rightmost_one ... FAILED
test carry_into_fractional_with_digits_to_right ... FAILED
test carry_into_integer ... ok
test explicit_positive ... FAILED
test gt ... FAILED
test gt_negative_and_zero ... FAILED
test cleanup_precision ... ok
test gt_positive_and_negative ... FAILED
test eq ... ok
test eq_vary_sig_digits ... FAILED
test lt ... FAILED
test gt_varying_positive_precisions ... FAILED
test multiply_by_negative ... FAILED
test ne ... FAILED
test mul ... ok
test gt_positive_and_zero ... FAILED
test gt_varying_negative_precisions ... FAILED
test sub_away_decimal ... ok
test simple_partial_cmp ... FAILED
test sub_borrow ... FAILED
test sub_borrow_integral ... FAILED
test sub ... ok
test negatives ... FAILED
test sub_borrow_integral_zeroes ... FAILED
test sub_carry_over_negative_with_fractional ... FAILED
test sub_carry_over_negative ... FAILED
test sub_id ... ok
test mul_id ... FAILED
test sub_into_fewer_digits ... FAILED
test unequal_number_of_decimal_places ... FAILED

failures:

---- add_borrow stdout ----

thread 'add_borrow' (32152) panicked at tests/decimal.rs:275:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "10", scale: 4 }
 right: Decimal { sign: 1, digits: "00099", scale: 4 }
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace

---- add_borrow_integral stdout ----

thread 'add_borrow_integral' (32153) panicked at tests/decimal.rs:287:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "10", scale: 2 }
 right: Decimal { sign: 1, digits: "099", scale: 2 }

---- add_carry_over_negative stdout ----

thread 'add_carry_over_negative' (32155) panicked at tests/decimal.rs:232:5:
assertion `left == right` failed
  left: Decimal { sign: -1, digits: "19", scale: 2 }
 right: Decimal { sign: -1, digits: "20", scale: 1 }

---- add_carry_over_negative_with_fractional stdout ----

thread 'add_carry_over_negative_with_fractional' (32156) panicked at tests/decimal.rs:244:5:
assertion `left == right` failed
  left: Decimal { sign: -1, digits: "19", scale: 2 }
 right: Decimal { sign: -1, digits: "201", scale: 2 }

---- add_into_fewer_digits stdout ----

thread 'add_into_fewer_digits' (32158) panicked at tests/decimal.rs:317:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "1", scale: 3 }
 right: Decimal { sign: 1, digits: "001", scale: 2 }

---- add_borrow_integral_zeroes stdout ----

thread 'add_borrow_integral_zeroes' (32154) panicked at tests/decimal.rs:299:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "1", scale: 2 }
 right: Decimal { sign: 1, digits: "001", scale: 2 }

---- add_uneven_position stdout ----

thread 'add_uneven_position' (32159) panicked at tests/decimal.rs:126:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "1", scale: 2 }
 right: Decimal { sign: 1, digits: "012", scale: 2 }

---- borrow_from_negative stdout ----

thread 'borrow_from_negative' (32161) panicked at tests/decimal.rs:311:5:
assertion `left == right` failed
  left: Decimal { sign: -1, digits: "10", scale: 2 }
 right: Decimal { sign: -1, digits: "099", scale: 2 }

---- carry_from_rightmost_into_integer stdout ----

thread 'carry_from_rightmost_into_integer' (32162) panicked at tests/decimal.rs:268:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "99", scale: 3 }
 right: Decimal { sign: 1, digits: "10", scale: 1 }

---- carry_from_rightmost_more stdout ----

thread 'carry_from_rightmost_more' (32163) panicked at tests/decimal.rs:262:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "9", scale: 3 }
 right: Decimal { sign: 1, digits: "01", scale: 1 }

---- carry_from_rightmost_one stdout ----

thread 'carry_from_rightmost_one' (32164) panicked at tests/decimal.rs:256:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "", scale: 2 }
 right: Decimal { sign: 1, digits: "01", scale: 1 }

---- carry_into_fractional_with_digits_to_right stdout ----

thread 'carry_into_fractional_with_digits_to_right' (32165) panicked at tests/decimal.rs:226:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "100", scale: 4 }
 right: Decimal { sign: 1, digits: "01001", scale: 4 }

---- explicit_positive stdout ----

thread 'explicit_positive' (32170) panicked at tests/decimal.rs:197:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "2", scale: 1 }
 right: Decimal { sign: 1, digits: "4", scale: 0 }

---- gt stdout ----

thread 'gt' (32171) panicked at tests/decimal.rs:38:9:
assertion failed: decimal(slice_2[1]) > decimal(slice_2[0])

---- gt_negative_and_zero stdout ----

thread 'gt_negative_and_zero' (32172) panicked at tests/decimal.rs:107:5:
assertion failed: decimal("0.0") > decimal("-0.1")

---- gt_positive_and_negative stdout ----

thread 'gt_positive_and_negative' (32173) panicked at tests/decimal.rs:170:5:
assertion failed: decimal("1.0") > decimal("-1.0")

---- eq_vary_sig_digits stdout ----

thread 'eq_vary_sig_digits' (32169) panicked at tests/decimal.rs:133:5:
assertion failed: decimal("1") == decimal("00000000000000001.000000000000000000")

---- lt stdout ----

thread 'lt' (32177) panicked at tests/decimal.rs:46:9:
assertion failed: decimal(slice_2[0]) < decimal(slice_2[1])

---- gt_varying_positive_precisions stdout ----

thread 'gt_varying_positive_precisions' (32176) panicked at tests/decimal.rs:162:5:
assertion failed: decimal("1.01") > decimal("1.0")

---- multiply_by_negative stdout ----

thread 'multiply_by_negative' (32180) panicked at tests/decimal.rs:203:5:
assertion `left == right` failed
  left: Decimal { sign: -1, digits: "", scale: 1 }
 right: Decimal { sign: -1, digits: "1", scale: 0 }

---- ne stdout ----

thread 'ne' (32181) panicked at tests/decimal.rs:31:5:
assertion failed: decimal(BIGS[0]) != decimal(BIGS[1])

---- gt_positive_and_zero stdout ----

thread 'gt_positive_and_zero' (32174) panicked at tests/decimal.rs:101:5:
assertion failed: decimal("0.1") > decimal("0.0")

---- gt_varying_negative_precisions stdout ----

thread 'gt_varying_negative_precisions' (32175) panicked at tests/decimal.rs:180:5:
assertion failed: decimal("-1.0") > decimal("-1.01")

---- simple_partial_cmp stdout ----

thread 'simple_partial_cmp' (32183) panicked at tests/decimal.rs:210:5:
assertion failed: decimal("1.0") < decimal("1.1")

---- sub_borrow stdout ----

thread 'sub_borrow' (32186) panicked at tests/decimal.rs:281:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "10", scale: 4 }
 right: Decimal { sign: 1, digits: "00099", scale: 4 }

---- sub_borrow_integral stdout ----

thread 'sub_borrow_integral' (32187) panicked at tests/decimal.rs:293:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "10", scale: 2 }
 right: Decimal { sign: 1, digits: "099", scale: 2 }

---- negatives stdout ----

thread 'negatives' (32182) panicked at tests/decimal.rs:189:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "", scale: 0 }
 right: Decimal { sign: -1, digits: "1", scale: 0 }

---- sub_borrow_integral_zeroes stdout ----

thread 'sub_borrow_integral_zeroes' (32188) panicked at tests/decimal.rs:305:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "1", scale: 2 }
 right: Decimal { sign: 1, digits: "001", scale: 2 }

---- sub_carry_over_negative_with_fractional stdout ----

thread 'sub_carry_over_negative_with_fractional' (32190) panicked at tests/decimal.rs:250:5:
assertion `left == right` failed
  left: Decimal { sign: -1, digits: "19", scale: 2 }
 right: Decimal { sign: -1, digits: "201", scale: 2 }

---- sub_carry_over_negative stdout ----

thread 'sub_carry_over_negative' (32189) panicked at tests/decimal.rs:238:5:
assertion `left == right` failed
  left: Decimal { sign: -1, digits: "19", scale: 2 }
 right: Decimal { sign: -1, digits: "20", scale: 1 }

---- mul_id stdout ----

thread 'mul_id' (32179) panicked at tests/decimal.rs:93:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "2", scale: 2 }
 right: Decimal { sign: 1, digits: "21", scale: 1 }

---- sub_into_fewer_digits stdout ----

thread 'sub_into_fewer_digits' (32192) panicked at tests/decimal.rs:324:5:
assertion `left == right` failed
  left: Decimal { sign: 1, digits: "1", scale: 3 }
 right: Decimal { sign: 1, digits: "001", scale: 2 }

---- unequal_number_of_decimal_places stdout ----

thread 'unequal_number_of_decimal_places' (32193) panicked at tests/decimal.rs:114:5:
assertion failed: decimal("3.14") > decimal("3.13")


failures:
    add_borrow
    add_borrow_integral
    add_borrow_integral_zeroes
    add_carry_over_negative
    add_carry_over_negative_with_fractional
    add_into_fewer_digits
    add_uneven_position
    borrow_from_negative
    carry_from_rightmost_into_integer
    carry_from_rightmost_more
    carry_from_rightmost_one
    carry_into_fractional_with_digits_to_right
    eq_vary_sig_digits
    explicit_positive
    gt
    gt_negative_and_zero
    gt_positive_and_negative
    gt_positive_and_zero
    gt_varying_negative_precisions
    gt_varying_positive_precisions
    lt
    mul_id
    multiply_by_negative
    ne
    negatives
    simple_partial_cmp
    sub_borrow
    sub_borrow_integral
    sub_borrow_integral_zeroes
    sub_carry_over_negative
    sub_carry_over_negative_with_fractional
    sub_into_fewer_digits
    unequal_number_of_decimal_places

test result: FAILED. 11 passed; 33 failed; 0 ignored; 0 measured; 0 filtered out; finished 

error: test failed, to rerun pass `--test decimal`

```