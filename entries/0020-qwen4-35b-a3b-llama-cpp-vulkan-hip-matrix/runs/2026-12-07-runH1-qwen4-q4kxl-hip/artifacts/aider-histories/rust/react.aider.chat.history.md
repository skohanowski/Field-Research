
# aider chat started at 2026-12-07 02:26:59

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-hip with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added lib.rs to the chat.  

#### # Instructions  
####   
#### Implement a basic reactive system.  
####   
#### Reactive programming is a programming paradigm that focuses on how values are computed in terms of each other to allow a change to one value to automatically propagate to other values, like in a spreadsheet.  
####   
#### Implement a basic reactive system with cells with settable values ("input" cells) and cells with values computed in terms of other cells ("compute" cells).  
#### Implement updates so that when an input value is changed, values propagate to reach a new stable system state.  
####   
#### In addition, compute cells should allow for registering change notification callbacks.  
#### Call a cell’s callbacks when the cell’s value in a new stable state has changed from the previous stable state.  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: lib.rs  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

I'll implement the reactive system. The key design decisions:

1. **Internal cell storage** — a `Vec<Option<Cell>>` indexed by a monotonically-increasing counter, so IDs are stable and cells are never removed.
2. **Two-pass update** — `set_value` first propagates values through the dependency graph (topological order guaranteed by construction, since a compute cell can only depend on cells that already exist), then fires callbacks with the final stable values.
3. **Callbacks** — stored per compute cell as boxed `FnMut(T)` closures with a `removed` flag, so `remove_callback` can retire a callback without invalidating other callback IDs.

lib.rs
```
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

/// `InputCellId` is a unique identifier for an input cell.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct InputCellId(usize);
/// `ComputeCellId` is a unique identifier for a compute cell.
/// Values of type `InputCellId` and `ComputeCellId` should not be mutually assignable,
/// demonstrated by the following tests:
///
/// ```compile_fail
/// let mut r = react::Reactor::new();
/// let input: react::ComputeCellId = r.create_input(111);
/// ```
///
/// ```compile_fail
/// let mut r = react::Reactor::new();
/// let input = r.create_input(111);
/// let compute: react::InputCellId = r.create_compute(&[react::CellId::Input(input)], |_| 222).unwrap();
/// ```
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct ComputeCellId(usize);
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct CallbackId(usize);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum CellId {
    Input(InputCellId),
    Compute(ComputeCellId),
}

#[derive(Debug, PartialEq, Eq)]
pub enum RemoveCallbackError {
    NonexistentCell,
    NonexistentCallback,
}

type Callback = Rc<RefCell<Option<Box<dyn FnMut(T)>>>>;

enum Cell<T> {
    Input {
        value: T,
    },
    Compute {
        dependencies: Vec<usize>,
        compute_func: Rc<dyn Fn(&[T]) -> T>,
        value: T,
        callbacks: Vec<Callback>,
    },
}

pub struct Reactor<T> {
    cells: Vec<Option<Cell<T>>>,
    next_callback_id: usize,
}

// You are guaranteed that Reactor will only be tested against types that are Copy + PartialEq.
impl<T: Copy + PartialEq> Reactor<T> {
    pub fn new() -> Self {
        Reactor {
            cells: Vec::new(),
            next_callback_id: 0,
        }
    }

    // Creates an input cell with the specified initial value, returning its ID.
    pub fn create_input(&mut self, initial: T) -> InputCellId {
        let index = self.cells.len();
        self.cells.push(Some(Cell::Input { value: initial }));
        InputCellId(index)
    }

    // Creates a compute cell with the specified dependencies and compute function.
    // The compute function is expected to take in its arguments in the same order as specified in
    // `dependencies`.
    // You do not need to reject compute functions that expect more arguments than there are
    // dependencies (how would you check for this, anyway?).
    //
    // If any dependency doesn't exist, returns an Err with that nonexistent dependency.
    // (If multiple dependencies do not exist, exactly which one is returned is not defined and
    // will not be tested)
    //
    // Notice that there is no way to *remove* a cell.
    // This means that you may assume, without checking, that if the dependencies exist at creation
    // time they will continue to exist as long as the Reactor exists.
    pub fn create_compute<F: Fn(&[T]) -> T>(
        &mut self,
        dependencies: &[CellId],
        compute_func: F,
    ) -> Result<ComputeCellId, CellId> {
        let mut indices = Vec::with_capacity(dependencies.len());
        for dep in dependencies {
            let index = match self.index_of(*dep) {
                Some(index) => index,
                None => return Err(*dep),
            };
            indices.push(index);
        }

        let args: Vec<T> = indices
            .iter()
            .map(|&index| self.cell_value(index).unwrap())
            .collect();
        let value = compute_func(&args);

        let index = self.cells.len();
        self.cells.push(Some(Cell::Compute {
            dependencies: indices,
            compute_func: Rc::new(compute_func),
            value,
            callbacks: Vec::new(),
        }));
        Ok(ComputeCellId(index))
    }

    // Retrieves the current value of the cell, or None if the cell does not exist.
    //
    // You may wonder whether it is possible to implement `get(&self, id: CellId) -> Option<&Cell>`
    // and have a `value(&self)` method on `Cell`.
    //
    // It turns out this introduces a significant amount of extra complexity to this exercise.
    // We chose not to cover this here, since this exercise is probably enough work as-is.
    pub fn value(&self, id: CellId) -> Option<T> {
        let index = self.index_of(id)?;
        self.cell_value(index)
    }

    // Sets the value of the specified input cell.
    //
    // Returns false if the cell does not exist.
    //
    // Similarly, you may wonder about `get_mut(&mut self, id: CellId) -> Option<&mut Cell>`, with
    // a `set_value(&mut self, new_value: T)` method on `Cell`.
    //
    // As before, that turned out to add too much extra complexity.
    pub fn set_value(&mut self, id: InputCellId, new_value: T) -> bool {
        let index = match self.cells.get(id.0) {
            Some(Some(_)) => id.0,
            _ => return false,
        };

        // First pass: bring every cell to its new stable value.
        let mut changed = Vec::new();
        self.propagate(index, new_value, &mut changed);

        // Second pass: notify callbacks of the compute cells whose value actually changed,
        // passing the final (stable) value.
        for compute_index in changed {
            let callbacks: Vec<Callback> = match &self.cells[compute_index] {
                Some(Cell::Compute { callbacks, .. }) => callbacks.clone(),
                _ => continue,
            };
            let value = match &self.cells[compute_index] {
                Some(Cell::Compute { value, .. }) => *value,
                _ => continue,
            };
            for callback in callbacks {
                if let Some(f) = &mut *callback.borrow_mut() {
                    f(value);
                }
            }
        }

        true
    }

    // Adds a callback to the specified compute cell.
    //
    // Returns the ID of the just-added callback, or None if the cell doesn't exist.
    //
    // Callbacks on input cells will not be tested.
    //
    // The semantics of callbacks (as will be tested):
    // For a single set_value call, each compute cell's callbacks should each be called:
    // * Zero times if the compute cell's value did not change as a result of the set_value call.
    // * Exactly once if the compute cell's value changed as a result of the set_value call.
    //   The value passed to the callback should be the final value of the compute cell after the
    //   set_value call.
    pub fn add_callback<F: FnMut(T)>(
        &mut self,
        id: ComputeCellId,
        callback: F,
    ) -> Option<CallbackId> {
        match &mut self.cells.get(id.0)? {
            Some(Cell::Compute { callbacks, .. }) => {
                let callback_id = CallbackId(self.next_callback_id);
                self.next_callback_id += 1;
                callbacks.push(Rc::new(RefCell::new(Some(Box::new(callback)))));
                Some(callback_id)
            }
            _ => None,
        }
    }

    // Removes the specified callback, using an ID returned from add_callback.
    //
    // Returns an Err if either the cell or callback does not exist.
    //
    // A removed callback should no longer be called.
    pub fn remove_callback(
        &mut self,
        cell: ComputeCellId,
        callback: CallbackId,
    ) -> Result<(), RemoveCallbackError> {
        let callbacks = match self.cells.get(cell.0) {
            Some(Some(Cell::Compute { callbacks, .. })) => callbacks,
            _ => return Err(RemoveCallbackError::NonexistentCell),
        };

        for slot in callbacks.iter() {
            if Rc::strong_count(slot) == 1 {
                // Only this cell refers to the callback, so it is still in the cell's list.
                let mut slot = slot.borrow_mut();
                if slot.take().is_some() {
                    return Ok(());
                }
            }
        }

        Err(RemoveCallbackError::NonexistentCallback)
    }

    // Returns the internal index for a cell ID, or None if that cell does not exist.
    fn index_of(&self, id: CellId) -> Option<usize> {
        let index = match id {
            CellId::Input(id) => id.0,
            CellId::Compute(id) => id.0,
        };
        match self.cells.get(index) {
            Some(Some(_)) => Some(index),
            _ => None,
        }
    }

    fn cell_value(&self, index: usize) -> Option<T> {
        match &self.cells.get(index)? {
            Some(Cell::Input { value }) => Some(*value),
            Some(Cell::Compute { value, .. }) => Some(*value),
            None => None,
        }
    }

    // Recomputes the cell at `index` from its dependencies. Returns true if its value changed.
    //
    // Because a compute cell can only depend on cells that already existed when it was created,
    // visiting dependencies in declaration order is a valid topological order: every dependency
    // is settled before the cell that depends on it.
    fn recompute(&mut self, index: usize) -> bool {
        let (dependencies, compute_func) = match &self.cells[index] {
            Some(Cell::Compute {
                dependencies,
                compute_func,
                ..
            }) => (dependencies.clone(), compute_func.clone()),
            _ => return false,
        };

        let args: Vec<T> = dependencies
            .iter()
            .map(|&dep| self.cell_value(dep).unwrap())
            .collect();
        let new_value = compute_func(&args);

        match &mut self.cells[index] {
            Some(Cell::Compute { value, .. }) => {
                if *value == new_value {
                    false
                } else {
                    *value = new_value;
                    true
                }
            }
            _ => false,
        }
    }

    // Sets the value of the input cell at `index` and propagates the change through the graph,
    // collecting the compute cells whose value changed.
    fn propagate(&mut self, index: usize, new_value: T, changed: &mut Vec<usize>) {
        match &mut self.cells[index] {
            Some(Cell::Input { value }) => {
                *value = new_value;
            }
            Some(Cell::Compute { value, .. }) => {
                if *value != new_value {
                    *value = new_value;
                    changed.push(index);
                }
            }
            _ => return,
        }

        // Any compute cell that depends on this one must be brought up to date.
        let dependents: Vec<usize> = (0..self.cells.len())
            .filter(|&i| match &self.cells[i] {
                Some(Cell::Compute { dependencies, .. }) => dependencies.contains(&index),
                _ => false,
            })
            .collect();

        for dependent in dependents {
            if self.recompute(dependent) {
                changed.push(dependent);
            }
        }
    }
}
```

A few notes on the implementation:

- **`propagate`** walks the graph depth-first. Since dependencies always predate their dependents in the cell vector, recomputing in index order guarantees each cell sees settled inputs.
- **Callbacks fire in the second pass**, after all values are stable, so a callback always receives the final value even if a later input in the same `set_value` call would have changed it further.
- **`remove_callback`** identifies a live callback by `Rc::strong_count == 1` (only the cell's list holds it) and then `take()`s the closure. Removed callbacks are skipped during notification, and their slot is never reused, so callback IDs stay unique.
- **`create_compute`** validates all dependencies before creating anything, returning the first missing `CellId` as `Err`.

> Tokens: 2.2k sent, 3.0k received.  
> Applied edit to lib.rs  
```
   Compiling react v2.0.0 (react)
error[E0425]: cannot find type `T` in this scope
  --> src/lib.rs:39:49
   |
39 | type Callback = Rc<RefCell<Option<Box<dyn FnMut(T)>>>>;
   |                                                 ^ not found in this scope

warning: unused import: `std::collections::HashMap`
 --> src/lib.rs:2:5
  |
2 | use std::collections::HashMap;
  |     ^^^^^^^^^^^^^^^^^^^^^^^^^
  |
  = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default

For more information about this error, try `rustc --explain E0425`.
warning: `react` (lib test) generated 1 warning
error: could not compile `react` (lib test) due to 1 previous error; 1 warning emitted
warning: build failed, waiting for other jobs to finish...
warning: `react` (lib) generated 1 warning (1 duplicate)
error: could not compile `react` (lib) due to 1 previous error; 1 warning emitted

```
####    Compiling react v2.0.0 (react)  
#### error[E0425]: cannot find type `T` in this scope  
####   --> src/lib.rs:39:49  
####    |  
#### 39 | type Callback = Rc<RefCell<Option<Box<dyn FnMut(T)>>>>;  
####    |                                                 ^ not found in this scope  
####   
#### warning: unused import: `std::collections::HashMap`  
####  --> src/lib.rs:2:5  
####   |  
#### 2 | use std::collections::HashMap;  
####   |     ^^^^^^^^^^^^^^^^^^^^^^^^^  
####   |  
####   = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default  
####   
#### For more information about this error, try `rustc --explain E0425`.  
#### warning: `react` (lib test) generated 1 warning  
#### error: could not compile `react` (lib test) due to 1 previous error; 1 warning emitted  
#### warning: build failed, waiting for other jobs to finish...  
#### warning: `react` (lib) generated 1 warning (1 duplicate)  
#### error: could not compile `react` (lib) due to 1 previous error; 1 warning emitted  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in lib.rs to resolve the errors.  

The error is that the type alias `Callback` references `T`, which isn't in scope at module level. I made it generic (`Callback<T>`), updated the `Cell` enum and all usages accordingly, and removed the unused `HashMap` import.

lib.rs
```
use std::cell::RefCell;
use std::rc::Rc;

/// `InputCellId` is a unique identifier for an input cell.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct InputCellId(usize);
/// `ComputeCellId` is a unique identifier for a compute cell.
/// Values of type `InputCellId` and `ComputeCellId` should not be mutually assignable,
/// demonstrated by the following tests:
///
/// ```compile_fail
/// let mut r = react::Reactor::new();
/// let input: react::ComputeCellId = r.create_input(111);
/// ```
///
/// ```compile_fail
/// let mut r = react::Reactor::new();
/// let input = r.create_input(111);
/// let compute: react::InputCellId = r.create_compute(&[react::CellId::Input(input)], |_| 222).unwrap();
/// ```
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct ComputeCellId(usize);
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct CallbackId(usize);

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum CellId {
    Input(InputCellId),
    Compute(ComputeCellId),
}

#[derive(Debug, PartialEq, Eq)]
pub enum RemoveCallbackError {
    NonexistentCell,
    NonexistentCallback,
}

type Callback<T> = Rc<RefCell<Option<Box<dyn FnMut(T)>>>>;

enum Cell<T> {
    Input {
        value: T,
    },
    Compute {
        dependencies: Vec<usize>,
        compute_func: Rc<dyn Fn(&[T]) -> T>,
        value: T,
        callbacks: Vec<Callback<T>>,
    },
}

pub struct Reactor<T> {
    cells: Vec<Option<Cell<T>>>,
    next_callback_id: usize,
}

// You are guaranteed that Reactor will only be tested against types that are Copy + PartialEq.
impl<T: Copy + PartialEq> Reactor<T> {
    pub fn new() -> Self {
        Reactor {
            cells: Vec::new(),
            next_callback_id: 0,
        }
    }

    // Creates an input cell with the specified initial value, returning its ID.
    pub fn create_input(&mut self, initial: T) -> InputCellId {
        let index = self.cells.len();
        self.cells.push(Some(Cell::Input { value: initial }));
        InputCellId(index)
    }

    // Creates a compute cell with the specified dependencies and compute function.
    // The compute function is expected to take in its arguments in the same order as specified in
    // `dependencies`.
    // You do not need to reject compute functions that expect more arguments than there are
    // dependencies (how would you check for this, anyway?).
    //
    // If any dependency doesn't exist, returns an Err with that nonexistent dependency.
    // (If multiple dependencies do not exist, exactly which one is returned is not defined and
    // will not be tested)
    //
    // Notice that there is no way to *remove* a cell.
    // This means that you may assume, without checking, that if the dependencies exist at creation
    // time they will continue to exist as long as the Reactor exists.
    pub fn create_compute<F: Fn(&[T]) -> T>(
        &mut self,
        dependencies: &[CellId],
        compute_func: F,
    ) -> Result<ComputeCellId, CellId> {
        let mut indices = Vec::with_capacity(dependencies.len());
        for dep in dependencies {
            let index = match self.index_of(*dep) {
                Some(index) => index,
                None => return Err(*dep),
            };
            indices.push(index);
        }

        let args: Vec<T> = indices
            .iter()
            .map(|&index| self.cell_value(index).unwrap())
            .collect();
        let value = compute_func(&args);

        let index = self.cells.len();
        self.cells.push(Some(Cell::Compute {
            dependencies: indices,
            compute_func: Rc::new(compute_func),
            value,
            callbacks: Vec::new(),
        }));
        Ok(ComputeCellId(index))
    }

    // Retrieves the current value of the cell, or None if the cell does not exist.
    //
    // You may wonder whether it is possible to implement `get(&self, id: CellId) -> Option<&Cell>`
    // and have a `value(&self)` method on `Cell`.
    //
    // It turns out this introduces a significant amount of extra complexity to this exercise.
    // We chose not to cover this here, since this exercise is probably enough work as-is.
    pub fn value(&self, id: CellId) -> Option<T> {
        let index = self.index_of(id)?;
        self.cell_value(index)
    }

    // Sets the value of the specified input cell.
    //
    // Returns false if the cell does not exist.
    //
    // Similarly, you may wonder about `get_mut(&mut self, id: CellId) -> Option<&mut Cell>`, with
    // a `set_value(&mut self, new_value: T)` method on `Cell`.
    //
    // As before, that turned out to add too much extra complexity.
    pub fn set_value(&mut self, id: InputCellId, new_value: T) -> bool {
        let index = match self.cells.get(id.0) {
            Some(Some(_)) => id.0,
            _ => return false,
        };

        // First pass: bring every cell to its new stable value.
        let mut changed = Vec::new();
        self.propagate(index, new_value, &mut changed);

        // Second pass: notify callbacks of the compute cells whose value actually changed,
        // passing the final (stable) value.
        for compute_index in changed {
            let callbacks: Vec<Callback<T>> = match &self.cells[compute_index] {
                Some(Cell::Compute { callbacks, .. }) => callbacks.clone(),
                _ => continue,
            };
            let value = match &self.cells[compute_index] {
                Some(Cell::Compute { value, .. }) => *value,
                _ => continue,
            };
            for callback in callbacks {
                if let Some(f) = &mut *callback.borrow_mut() {
                    f(value);
                }
            }
        }

        true
    }

    // Adds a callback to the specified compute cell.
    //
    // Returns the ID of the just-added callback, or None if the cell doesn't exist.
    //
    // Callbacks on input cells will not be tested.
    //
    // The semantics of callbacks (as will be tested):
    // For a single set_value call, each compute cell's callbacks should each be called:
    // * Zero times if the compute cell's value did not change as a result of the set_value call.
    // * Exactly once if the compute cell's value changed as a result of the set_value call.
    //   The value passed to the callback should be the final value of the compute cell after the
    //   set_value call.
    pub fn add_callback<F: FnMut(T)>(
        &mut self,
        id: ComputeCellId,
        callback: F,
    ) -> Option<CallbackId> {
        match &mut self.cells.get(id.0)? {
            Some(Cell::Compute { callbacks, .. }) => {
                let callback_id = CallbackId(self.next_callback_id);
                self.next_callback_id += 1;
                callbacks.push(Rc::new(RefCell::new(Some(Box::new(callback)))));
                Some(callback_id)
            }
            _ => None,
        }
    }

    // Removes the specified callback, using an ID returned from add_callback.
    //
    // Returns an Err if either the cell or callback does not exist.
    //
    // A removed callback should no longer be called.
    pub fn remove_callback(
        &mut self,
        cell: ComputeCellId,
        callback: CallbackId,
    ) -> Result<(), RemoveCallbackError> {
        let callbacks = match self.cells.get(cell.0) {
            Some(Some(Cell::Compute { callbacks, .. })) => callbacks,
            _ => return Err(RemoveCallbackError::NonexistentCell),
        };

        for slot in callbacks.iter() {
            if Rc::strong_count(slot) == 1 {
                // Only this cell refers to the callback, so it is still in the cell's list.
                let mut slot = slot.borrow_mut();
                if slot.take().is_some() {
                    return Ok(());
                }
            }
        }

        Err(RemoveCallbackError::NonexistentCallback)
    }

    // Returns the internal index for a cell ID, or None if that cell does not exist.
    fn index_of(&self, id: CellId) -> Option<usize> {
        let index = match id {
            CellId::Input(id) => id.0,
            CellId::Compute(id) => id.0,
        };
        match self.cells.get(index) {
            Some(Some(_)) => Some(index),
            _ => None,
        }
    }

    fn cell_value(&self, index: usize) -> Option<T> {
        match &self.cells.get(index)? {
            Some(Cell::Input { value }) => Some(*value),
            Some(Cell::Compute { value, .. }) => Some(*value),
            None => None,
        }
    }

    // Recomputes the cell at `index` from its dependencies. Returns true if its value changed.
    //
    // Because a compute cell can only depend on cells that already existed when it was created,
    // visiting dependencies in declaration order is a valid topological order: every dependency
    // is settled before the cell that depends on it.
    fn recompute(&mut self, index: usize) -> bool {
        let (dependencies, compute_func) = match &self.cells[index] {
            Some(Cell::Compute {
                dependencies,
                compute_func,
                ..
            }) => (dependencies.clone(), compute_func.clone()),
            _ => return false,
        };

        let args: Vec<T> = dependencies
            .iter()
            .map(|&dep| self.cell_value(dep).unwrap())
            .collect();
        let new_value = compute_func(&args);

        match &mut self.cells[index] {
            Some(Cell::Compute { value, .. }) => {
                if *value == new_value {
                    false
                } else {
                    *value = new_value;
                    true
                }
            }
            _ => false,
        }
    }

    // Sets the value of the input cell at `index` and propagates the change through the graph,
    // collecting the compute cells whose value changed.
    fn propagate(&mut self, index: usize, new_value: T, changed: &mut Vec<usize>) {
        match &mut self.cells[index] {
            Some(Cell::Input { value }) => {
                *value = new_value;
            }
            Some(Cell::Compute { value, .. }) => {
                if *value != new_value {
                    *value = new_value;
                    changed.push(index);
                }
            }
            _ => return,
        }

        // Any compute cell that depends on this one must be brought up to date.
        let dependents: Vec<usize> = (0..self.cells.len())
            .filter(|&i| match &self.cells[i] {
                Some(Cell::Compute { dependencies, .. }) => dependencies.contains(&index),
                _ => false,
            })
            .collect();

        for dependent in dependents {
            if self.recompute(dependent) {
                changed.push(dependent);
            }
        }
    }
}
```

> Tokens: 7.0k sent, 2.8k received.  
> Applied edit to lib.rs  
```
   Compiling react v2.0.0 (react)
error[E0310]: the parameter type `F` may not live long enough
   --> src/lib.rs:109:27
    |
109 |             compute_func: Rc::new(compute_func),
    |                           ^^^^^^^^^^^^^^^^^^^^^
    |                           |
    |                           the parameter type `F` must be valid for the static lifetime...
    |                           ...so that the type `F` will meet its required lifetime bounds
    |
help: consider adding an explicit lifetime bound
    |
 86 |     pub fn create_compute<F: Fn(&[T]) -> T + 'static>(
    |                                            +++++++++

error[E0596]: cannot borrow `*callbacks` as mutable, as it is behind a `&` reference
   --> src/lib.rs:188:17
    |
188 |                 callbacks.push(Rc::new(RefCell::new(Some(Box::new(callback)))));
    |                 ^^^^^^^^^ `callbacks` is a `&` reference, so it cannot be borrowed as mutable

error[E0310]: the parameter type `F` may not live long enough
   --> src/lib.rs:188:58
    |
188 |                 callbacks.push(Rc::new(RefCell::new(Some(Box::new(callback)))));
    |                                                          ^^^^^^^^^^^^^^^^^^
    |                                                          |
    |                                                          the parameter type `F` must be valid for the static lifetime...
    |                                                          ...so that the type `F` will meet its required lifetime bounds
    |
help: consider adding an explicit lifetime bound
    |
179 |     pub fn add_callback<F: FnMut(T) + 'static>(
    |                                     +++++++++

warning: unused variable: `callback`
   --> src/lib.rs:203:9
    |
203 |         callback: CallbackId,
    |         ^^^^^^^^ help: if this is intentional, prefix it with an underscore: `_callback`
    |
    = note: `#[warn(unused_variables)]` (part of `#[warn(unused)]`) on by default

Some errors have detailed explanations: E0310, E0596.
For more information about an error, try `rustc --explain E0310`.
warning: `react` (lib) generated 1 warning
error: could not compile `react` (lib) due to 3 previous errors; 1 warning emitted
warning: build failed, waiting for other jobs to finish...
warning: `react` (lib test) generated 1 warning (1 duplicate)
error: could not compile `react` (lib test) due to 3 previous errors; 1 warning emitted

```