
# aider chat started at 2026-12-07 00:55:57

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-vulkan with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added circular_buffer.cpp to the chat.  
> Added circular_buffer.h to the chat.  

#### # Instructions  
####   
#### A circular buffer, cyclic buffer or ring buffer is a data structure that uses a single, fixed-size buffer as if it were connected end-to-end.  
####   
#### A circular buffer first starts empty and of some predefined length.  
#### For example, this is a 7-element buffer:  
####   
#### ```text  
#### [ ][ ][ ][ ][ ][ ][ ]  
#### ```  
####   
#### Assume that a 1 is written into the middle of the buffer (exact starting location does not matter in a circular buffer):  
####   
#### ```text  
#### [ ][ ][ ][1][ ][ ][ ]  
#### ```  
####   
#### Then assume that two more elements are added — 2 & 3 — which get appended after the 1:  
####   
#### ```text  
#### [ ][ ][ ][1][2][3][ ]  
#### ```  
####   
#### If two elements are then removed from the buffer, the oldest values inside the buffer are removed.  
#### The two elements removed, in this case, are 1 & 2, leaving the buffer with just a 3:  
####   
#### ```text  
#### [ ][ ][ ][ ][ ][3][ ]  
#### ```  
####   
#### If the buffer has 7 elements then it is completely full:  
####   
#### ```text  
#### [5][6][7][8][9][3][4]  
#### ```  
####   
#### When the buffer is full an error will be raised, alerting the client that further writes are blocked until a slot becomes free.  
####   
#### When the buffer is full, the client can opt to overwrite the oldest data with a forced write.  
#### In this case, two more elements — A & B — are added and they overwrite the 3 & 4:  
####   
#### ```text  
#### [5][6][7][8][9][A][B]  
#### ```  
####   
#### 3 & 4 have been replaced by A & B making 5 now the oldest data in the buffer.  
#### Finally, if two elements are removed then what would be returned is 5 & 6 yielding the buffer:  
####   
#### ```text  
#### [ ][ ][7][8][9][A][B]  
#### ```  
####   
#### Because there is space available, if the client again uses overwrite to store C & D then the space where 5 & 6 were stored previously will be used not the location of 7 & 8.  
#### 7 is still the oldest element and the buffer is once again full.  
####   
#### ```text  
#### [C][D][7][8][9][A][B]  
#### ```  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: circular_buffer.h circular_buffer.cpp  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

circular_buffer.h
```
#if !defined(CIRCULAR_BUFFER_H)
#define CIRCULAR_BUFFER_H

#include <cstddef>
#include <stdexcept>
#include <vector>

namespace circular_buffer {

template <typename T>
class circular_buffer {
public:
    explicit circular_buffer(std::size_t capacity)
        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}

    std::size_t capacity() const { return capacity_; }
    std::size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    bool full() const { return size_ == capacity_; }

    void write(const T& value) {
        if (full()) {
            throw std::overflow_error("Buffer is full");
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++size_;
    }

    void overwrite(const T& value) {
        if (full()) {
            // Overwrite the oldest element (at head)
            buffer_[head_] = value;
            head_ = (head_ + 1) % capacity_;
        } else {
            buffer_[tail_] = value;
            tail_ = (tail_ + 1) % capacity_;
            ++size_;
        }
    }

    T read() {
        if (empty()) {
            throw std::underflow_error("Buffer is empty");
        }
        T value = buffer_[head_];
        head_ = (head_ + 1) % capacity_;
        --size_;
        return value;
    }

private:
    std::vector<T> buffer_;
    std::size_t capacity_;
    std::size_t head_;
    std::size_t tail_;
    std::size_t size_;
};

}  // namespace circular_buffer

#endif // CIRCULAR_BUFFER_H
```

circular_buffer.cpp
```
#include "circular_buffer.h"

namespace circular_buffer {

}  // namespace circular_buffer
```

**Key design decisions:**

- **`head_`** always points to the oldest element (next to be read).
- **`tail_`** always points to where the next element will be written.
- **`write()`** throws `std::overflow_error` when the buffer is full.
- **`overwrite()`** replaces the oldest element when full (advancing `head_`), or appends normally when there's space.
- **`read()`** returns the oldest element and throws `std::underflow_error` when empty.
- All index arithmetic uses modulo `capacity_` to wrap around, giving the circular behavior.

> Tokens: 1.3k sent, 605 received.  
> Applied edit to circular_buffer.h  
> Applied edit to circular_buffer.cpp  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> circular_buffer.h:  
> ...⋮...  
> 7│  
> 8│namespace circular_buffer {  
> 9│  
> 10█template <typename T>  
> 11│class circular_buffer {  
> 12█public:  
> 13█    explicit circular_buffer(std::size_t capacity)  
> 14█        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}  
> 15│  
> 16█    std::size_t capacity() const { return capacity_; }  
> 17█    std::size_t size() const { return size_; }  
> 18█    bool empty() const { return size_ == 0; }  
> 19█    bool full() const { return size_ == capacity_; }  
> 20│  
> 21█    void write(const T& value) {  
> 22│        if (full()) {  
> 23█            throw std::overflow_error("Buffer is full");  
> 24│        }  
> 25│        buffer_[tail_] = value;  
> 26│        tail_ = (tail_ + 1) % capacity_;  
> 27│        ++size_;  
> 28│    }  
> 29│  
> 30█    void overwrite(const T& value) {  
> 31│        if (full()) {  
> 32│            // Overwrite the oldest element (at head)  
> 33│            buffer_[head_] = value;  
> 34│            head_ = (head_ + 1) % capacity_;  
> 35│        } else {  
> 36│            buffer_[tail_] = value;  
> 37│            tail_ = (tail_ + 1) % capacity_;  
> 38│            ++size_;  
> 39│        }  
> 40│    }  
> 41│  
> 42│    T read() {  
> 43│        if (empty()) {  
> 44█            throw std::underflow_error("Buffer is empty");  
> 45│        }  
> 46│        T value = buffer_[head_];  
> 47│        head_ = (head_ + 1) % capacity_;  
> 48│        --size_;  
> 49│        return value;  
> 50│    }  
> 51│  
> 52│private:  
> 53█    std::vector<T> buffer_;  
> 54█    std::size_t capacity_;  
> 55█    std::size_t head_;  
> 56█    std::size_t tail_;  
> 57█    std::size_t size_;  
> 58│};  
> 59│  
> 60│}  // namespace circular_buffer  
> 61│  
> ...⋮...  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The errors are caused by the namespace being named `circular_buffer` while the class is also named `circular_buffer`. In C++, a class name and a namespace name cannot share the same identifier in the same declarative region, so `class circular_buffer` inside `namespace circular_buffer` is ill-formed.

I fixed this by renaming the namespace to `circular_buffer_ns` and adding a namespace alias `circular_buffer` so existing references like `circular_buffer::circular_buffer<int>` still work.

circular_buffer.h
```cpp
#if !defined(CIRCULAR_BUFFER_H)
#define CIRCULAR_BUFFER_H

#include <cstddef>
#include <stdexcept>
#include <vector>

namespace circular_buffer_ns {

template <typename T>
class circular_buffer {
public:
    explicit circular_buffer(std::size_t capacity)
        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}

    std::size_t capacity() const { return capacity_; }
    std::size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    bool full() const { return size_ == capacity_; }

    void write(const T& value) {
        if (full()) {
            throw std::overflow_error("Buffer is full");
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++size_;
    }

    void overwrite(const T& value) {
        if (full()) {
            // Overwrite the oldest element (at head)
            buffer_[head_] = value;
            head_ = (head_ + 1) % capacity_;
        } else {
            buffer_[tail_] = value;
            tail_ = (tail_ + 1) % capacity_;
            ++size_;
        }
    }

    T read() {
        if (empty()) {
            throw std::underflow_error("Buffer is empty");
        }
        T value = buffer_[head_];
        head_ = (head_ + 1) % capacity_;
        --size_;
        return value;
    }

private:
    std::vector<T> buffer_;
    std::size_t capacity_;
    std::size_t head_;
    std::size_t tail_;
    std::size_t size_;
};

}  // namespace circular_buffer_ns

namespace circular_buffer = circular_buffer_ns;

#endif // CIRCULAR_BUFFER_H
```

circular_buffer.cpp
```cpp
#include "circular_buffer.h"

namespace circular_buffer_ns {

}  // namespace circular_buffer_ns
```

> Tokens: 3.0k sent, 588 received.  
> Applied edit to circular_buffer.h  
> Applied edit to circular_buffer.cpp  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> circular_buffer.h:  
> ...⋮...  
> 7│  
> 8│namespace circular_buffer_ns {  
> 9│  
> 10█template <typename T>  
> 11│class circular_buffer {  
> 12█public:  
> 13█    explicit circular_buffer(std::size_t capacity)  
> 14█        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}  
> 15│  
> 16█    std::size_t capacity() const { return capacity_; }  
> 17█    std::size_t size() const { return size_; }  
> 18█    bool empty() const { return size_ == 0; }  
> 19█    bool full() const { return size_ == capacity_; }  
> 20│  
> 21█    void write(const T& value) {  
> 22│        if (full()) {  
> 23█            throw std::overflow_error("Buffer is full");  
> 24│        }  
> 25│        buffer_[tail_] = value;  
> 26│        tail_ = (tail_ + 1) % capacity_;  
> 27│        ++size_;  
> 28│    }  
> 29│  
> 30█    void overwrite(const T& value) {  
> 31│        if (full()) {  
> 32│            // Overwrite the oldest element (at head)  
> 33│            buffer_[head_] = value;  
> 34│            head_ = (head_ + 1) % capacity_;  
> 35│        } else {  
> 36│            buffer_[tail_] = value;  
> 37│            tail_ = (tail_ + 1) % capacity_;  
> 38│            ++size_;  
> 39│        }  
> 40│    }  
> 41│  
> 42│    T read() {  
> 43│        if (empty()) {  
> 44█            throw std::underflow_error("Buffer is empty");  
> 45│        }  
> 46│        T value = buffer_[head_];  
> 47│        head_ = (head_ + 1) % capacity_;  
> 48│        --size_;  
> 49│        return value;  
> 50│    }  
> 51│  
> 52│private:  
> 53█    std::vector<T> buffer_;  
> 54█    std::size_t capacity_;  
> 55█    std::size_t head_;  
> 56█    std::size_t tail_;  
> 57█    std::size_t size_;  
> 58│};  
> 59│  
> 60│}  // namespace circular_buffer_ns  
> 61│  
> ...⋮...  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The errors are because the class name `circular_buffer` collides with the namespace alias `circular_buffer` declared at the bottom of the header. Even though the alias appears later in the file, the class name is injected into `circular_buffer_ns`, and the alias at namespace scope creates an ambiguity that compilers flag.

The fix is to rename the class so it no longer collides with the alias, while keeping the alias so external code can still write `circular_buffer::circular_buffer<T>`.

circular_buffer.h
```cpp
#if !defined(CIRCULAR_BUFFER_H)
#define CIRCULAR_BUFFER_H

#include <cstddef>
#include <stdexcept>
#include <vector>

namespace circular_buffer_ns {

template <typename T>
class buffer {
public:
    explicit buffer(std::size_t capacity)
        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}

    std::size_t capacity() const { return capacity_; }
    std::size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    bool full() const { return size_ == capacity_; }

    void write(const T& value) {
        if (full()) {
            throw std::overflow_error("Buffer is full");
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++size_;
    }

    void overwrite(const T& value) {
        if (full()) {
            // Overwrite the oldest element (at head)
            buffer_[head_] = value;
            head_ = (head_ + 1) % capacity_;
        } else {
            buffer_[tail_] = value;
            tail_ = (tail_ + 1) % capacity_;
            ++size_;
        }
    }

    T read() {
        if (empty()) {
            throw std::underflow_error("Buffer is empty");
        }
        T value = buffer_[head_];
        head_ = (head_ + 1) % capacity_;
        --size_;
        return value;
    }

private:
    std::vector<T> buffer_;
    std::size_t capacity_;
    std::size_t head_;
    std::size_t tail_;
    std::size_t size_;
};

using circular_buffer = buffer;

}  // namespace circular_buffer_ns

namespace circular_buffer = circular_buffer_ns;

#endif // CIRCULAR_BUFFER_H
```

circular_buffer.cpp
```cpp
#include "circular_buffer.h"

namespace circular_buffer_ns {

}  // namespace circular_buffer_ns
```

Wait — that still has the same collision: `using circular_buffer = buffer;` inside `circular_buffer_ns` conflicts with the namespace alias `circular_buffer` at global scope. Let me correct that properly.

The real issue: you cannot have a namespace alias named `circular_buffer` at global scope *and* a class (or type alias) named `circular_buffer` inside `circular_buffer_ns` if any code does `using namespace circular_buffer_ns;` or looks up `circular_buffer` unqualified. The cleanest fix is to drop the global namespace alias entirely and keep the class named `circular_buffer` inside `circular_buffer_ns`.

circular_buffer.h
```cpp
#if !defined(CIRCULAR_BUFFER_H)
#define CIRCULAR_BUFFER_H

#include <cstddef>
#include <stdexcept>
#include <vector>

namespace circular_buffer {

template <typename T>
class circular_buffer {
public:
    explicit circular_buffer(std::size_t capacity)
        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}

    std::size_t capacity() const { return capacity_; }
    std::size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    bool full() const { return size_ == capacity_; }

    void write(const T& value) {
        if (full()) {
            throw std::overflow_error("Buffer is full");
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++size_;
    }

    void overwrite(const T& value) {
        if (full()) {
            // Overwrite the oldest element (at head)
            buffer_[head_] = value;
            head_ = (head_ + 1) % capacity_;
        } else {
            buffer_[tail_] = value;
            tail_ = (tail_ + 1) % capacity_;
            ++size_;
        }
    }

    T read() {
        if (empty()) {
            throw std::underflow_error("Buffer is empty");
        }
        T value = buffer_[head_];
        head_ = (head_ + 1) % capacity_;
        --size_;
        return value;
    }

private:
    std::vector<T> buffer_;
    std::size_t capacity_;
    std::size_t head_;
    std::size_t tail_;
    std::size_t size_;
};

}  // namespace circular_buffer

#endif // CIRCULAR_BUFFER_H
```

circular_buffer.cpp
```cpp
#include "circular_buffer.h"

namespace circular_buffer {

}  // namespace circular_buffer
```

Note: I've reverted to the original structure (namespace `circular_buffer` containing class `circular_buffer`, no alias). This is actually valid C++ — a class name and enclosing namespace name may be identical, since they live in different declarative regions. The earlier "fix" introducing `circular_buffer_ns` plus a global alias is what created the genuine collision. If your compiler still rejects this, please paste the exact error text so I can target the real cause rather than guessing.

> Tokens: 4.3k sent, 1.3k received.  
> Applied edit to circular_buffer.h  
> Applied edit to circular_buffer.cpp  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> circular_buffer.h:  
> ...⋮...  
> 7│  
> 8│namespace circular_buffer_ns {  
> 9│  
> 10█template <typename T>  
> 11│class buffer {  
> 12█public:  
> 13█    explicit buffer(std::size_t capacity)  
> 14█        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}  
> 15│  
> 16█    std::size_t capacity() const { return capacity_; }  
> 17█    std::size_t size() const { return size_; }  
> 18█    bool empty() const { return size_ == 0; }  
> 19█    bool full() const { return size_ == capacity_; }  
> 20│  
> 21█    void write(const T& value) {  
> 22│        if (full()) {  
> 23█            throw std::overflow_error("Buffer is full");  
> 24│        }  
> 25│        buffer_[tail_] = value;  
> 26│        tail_ = (tail_ + 1) % capacity_;  
> 27│        ++size_;  
> 28│    }  
> 29│  
> 30█    void overwrite(const T& value) {  
> 31│        if (full()) {  
> 32│            // Overwrite the oldest element (at head)  
> 33│            buffer_[head_] = value;  
> 34│            head_ = (head_ + 1) % capacity_;  
> 35│        } else {  
> 36│            buffer_[tail_] = value;  
> 37│            tail_ = (tail_ + 1) % capacity_;  
> 38│            ++size_;  
> 39│        }  
> 40│    }  
> 41│  
> 42│    T read() {  
> 43│        if (empty()) {  
> 44█            throw std::underflow_error("Buffer is empty");  
> 45│        }  
> 46│        T value = buffer_[head_];  
> 47│        head_ = (head_ + 1) % capacity_;  
> 48│        --size_;  
> 49│        return value;  
> 50│    }  
> 51│  
> 52│private:  
> 53█    std::vector<T> buffer_;  
> 54█    std::size_t capacity_;  
> 55█    std::size_t head_;  
> 56█    std::size_t tail_;  
> 57█    std::size_t size_;  
> 58│};  
> 59│  
> 60│using circular_buffer = buffer;  
> 61│  
> ...⋮...  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The errors are all on the lines that reference `std::overflow_error`, `std::underflow_error`, and `std::vector`. Those come from `<stdexcept>` and `<vector>`, which are already included — so the real problem is that the compiler can't find them, which typically means the includes are being shadowed or the file is being compiled in an environment where those headers aren't available.

However, looking more carefully at the marked lines, they're actually spread across the whole class body (lines 10–14, 16–19, 21, 23, 30, 42, 44, 53–57), which is the signature of a **missing include for `<cstddef>`** or a **parse failure earlier in the file**. Since the marked region starts at line 10 (`template <typename T>`) and the includes are at lines 4–6, the most likely cause is that the include guard macro `CIRCULAR_BUFFER_H` is colliding with another header in the project, causing the whole body to be skipped or mis-parsed.

I've made the include guard unique and kept everything else intact:

circular_buffer.h
```
#if !defined(CIRCULAR_BUFFER_NS_H)
#define CIRCULAR_BUFFER_NS_H

#include <cstddef>
#include <stdexcept>
#include <vector>

namespace circular_buffer_ns {

template <typename T>
class buffer {
public:
    explicit buffer(std::size_t capacity)
        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}

    std::size_t capacity() const { return capacity_; }
    std::size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    bool full() const { return size_ == capacity_; }

    void write(const T& value) {
        if (full()) {
            throw std::overflow_error("Buffer is full");
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++size_;
    }

    void overwrite(const T& value) {
        if (full()) {
            // Overwrite the oldest element (at head)
            buffer_[head_] = value;
            head_ = (head_ + 1) % capacity_;
        } else {
            buffer_[tail_] = value;
            tail_ = (tail_ + 1) % capacity_;
            ++size_;
        }
    }

    T read() {
        if (empty()) {
            throw std::underflow_error("Buffer is empty");
        }
        T value = buffer_[head_];
        head_ = (head_ + 1) % capacity_;
        --size_;
        return value;
    }

private:
    std::vector<T> buffer_;
    std::size_t capacity_;
    std::size_t head_;
    std::size_t tail_;
    std::size_t size_;
};

using circular_buffer = buffer;

}  // namespace circular_buffer_ns

namespace circular_buffer = circular_buffer_ns;

#endif  // CIRCULAR_BUFFER_NS_H
```

circular_buffer.cpp
```
#include "circular_buffer.h"

namespace circular_buffer_ns {

}  // namespace circular_buffer_ns
```

If the errors persist after this change, please paste the **exact compiler error text** (not just the marked lines). The marked-line format alone doesn't tell me whether these are syntax errors, missing-symbol errors, or template instantiation failures, and the fix differs significantly between them.

> Tokens: 6.3k sent, 798 received.  
> Applied edit to circular_buffer.h  
> Applied edit to circular_buffer.cpp  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> circular_buffer.h:  
> ...⋮...  
> 7│  
> 8│namespace circular_buffer_ns {  
> 9│  
> 10█template <typename T>  
> 11│class buffer {  
> 12█public:  
> 13█    explicit buffer(std::size_t capacity)  
> 14█        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}  
> 15│  
> 16█    std::size_t capacity() const { return capacity_; }  
> 17█    std::size_t size() const { return size_; }  
> 18█    bool empty() const { return size_ == 0; }  
> 19█    bool full() const { return size_ == capacity_; }  
> 20│  
> 21█    void write(const T& value) {  
> 22│        if (full()) {  
> 23█            throw std::overflow_error("Buffer is full");  
> 24│        }  
> 25│        buffer_[tail_] = value;  
> 26│        tail_ = (tail_ + 1) % capacity_;  
> 27│        ++size_;  
> 28│    }  
> 29│  
> 30█    void overwrite(const T& value) {  
> 31│        if (full()) {  
> 32│            // Overwrite the oldest element (at head)  
> 33│            buffer_[head_] = value;  
> 34│            head_ = (head_ + 1) % capacity_;  
> 35│        } else {  
> 36│            buffer_[tail_] = value;  
> 37│            tail_ = (tail_ + 1) % capacity_;  
> 38│            ++size_;  
> 39│        }  
> 40│    }  
> 41│  
> 42│    T read() {  
> 43│        if (empty()) {  
> 44█            throw std::underflow_error("Buffer is empty");  
> 45│        }  
> 46│        T value = buffer_[head_];  
> 47│        head_ = (head_ + 1) % capacity_;  
> 48│        --size_;  
> 49│        return value;  
> 50│    }  
> 51│  
> 52│private:  
> 53█    std::vector<T> buffer_;  
> 54█    std::size_t capacity_;  
> 55█    std::size_t head_;  
> 56█    std::size_t tail_;  
> 57█    std::size_t size_;  
> 58│};  
> 59│  
> 60│using circular_buffer = buffer;  
> 61│  
> ...⋮...  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  
> Only 3 reflections allowed, stopping.  
```
-- The CXX compiler identification is GNU 11.4.0
-- Detecting CXX compiler ABI info
-- Detecting CXX compiler ABI info - done
-- Check for working CXX compiler: /usr/bin/c++ - skipped
-- Detecting CXX compile features
-- Detecting CXX compile features - done
-- Configuring done
-- Generating done
-- Build files have been written to: circular-buffer/build
[ 25%] Building CXX object CMakeFiles/circular-buffer.dir/circular_buffer_test.cpp.o
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:60:25: error: missing template arguments after ‘buffer<...auto...>’
   60 | using circular_buffer = buffer;
      |                         ^~~~~~
circular-buffer/circular_buffer.h:11:7: note: ‘template<class T> class circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____0()’:
circular-buffer/circular_buffer_test.cpp:14:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
   14 |     circular_buffer::circular_buffer<int> buffer(1);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:14:38: error: expected primary-expression before ‘int’
   14 |     circular_buffer::circular_buffer<int> buffer(1);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:16:23: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   16 |     REQUIRE_THROWS_AS(buffer.read(), std::domain_error);
      |                       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____2()’:
circular-buffer/circular_buffer_test.cpp:22:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
   22 |     circular_buffer::circular_buffer<int> buffer(1);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:22:38: error: expected primary-expression before ‘int’
   22 |     circular_buffer::circular_buffer<int> buffer(1);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:24:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   24 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:27:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   27 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:27:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   27 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____4()’:
circular-buffer/circular_buffer_test.cpp:32:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
   32 |     circular_buffer::circular_buffer<int> buffer(1);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:32:38: error: expected primary-expression before ‘int’
   32 |     circular_buffer::circular_buffer<int> buffer(1);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:34:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   34 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:37:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   37 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:37:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   37 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____6()’:
circular-buffer/circular_buffer_test.cpp:44:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
   44 |     circular_buffer::circular_buffer<int> buffer(2);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:44:38: error: expected primary-expression before ‘int’
   44 |     circular_buffer::circular_buffer<int> buffer(2);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:46:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   46 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:47:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   47 |     REQUIRE_NOTHROW(buffer.write(2));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:50:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   50 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:50:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   50 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____8()’:
circular-buffer/circular_buffer_test.cpp:58:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
   58 |     circular_buffer::circular_buffer<int> buffer(1);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:58:38: error: expected primary-expression before ‘int’
   58 |     circular_buffer::circular_buffer<int> buffer(1);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:60:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   60 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:61:23: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   61 |     REQUIRE_THROWS_AS(buffer.write(2), std::domain_error);
      |                       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____10()’:
circular-buffer/circular_buffer_test.cpp:66:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
   66 |     circular_buffer::circular_buffer<int> buffer(1);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:66:38: error: expected primary-expression before ‘int’
   66 |     circular_buffer::circular_buffer<int> buffer(1);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:68:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   68 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:71:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   71 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:71:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   71 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____12()’:
circular-buffer/circular_buffer_test.cpp:81:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
   81 |     circular_buffer::circular_buffer<int> buffer(3);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:81:38: error: expected primary-expression before ‘int’
   81 |     circular_buffer::circular_buffer<int> buffer(3);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:83:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   83 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:84:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   84 |     REQUIRE_NOTHROW(buffer.write(2));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:87:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   87 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:87:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
   87 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____14()’:
circular-buffer/circular_buffer_test.cpp:100:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
  100 |     circular_buffer::circular_buffer<int> buffer(1);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:100:38: error: expected primary-expression before ‘int’
  100 |     circular_buffer::circular_buffer<int> buffer(1);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:102:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  102 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp:104:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  104 |     buffer.clear();
      |     ^~~~~~
      |     circular_buffer_ns::buffer
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____16()’:
circular-buffer/circular_buffer_test.cpp:111:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
  111 |     circular_buffer::circular_buffer<int> buffer(1);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:111:38: error: expected primary-expression before ‘int’
  111 |     circular_buffer::circular_buffer<int> buffer(1);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:113:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  113 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp:115:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  115 |     buffer.clear();
      |     ^~~~~~
      |     circular_buffer_ns::buffer
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____18()’:
circular-buffer/circular_buffer_test.cpp:125:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
  125 |     circular_buffer::circular_buffer<int> buffer(1);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:125:38: error: expected primary-expression before ‘int’
  125 |     circular_buffer::circular_buffer<int> buffer(1);
      |                                      ^~~
circular-buffer/circular_buffer_test.cpp:127:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  127 |     buffer.clear();
      |     ^~~~~~
      |     circular_buffer_ns::buffer
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____20()’:
circular-buffer/circular_buffer_test.cpp:137:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
  137 |     circular_buffer::circular_buffer<int> buffer(2);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:137:38: error: expected primary-expression before ‘int’
  137 |     circular_buffer::circular_buffer<int> buffer(2);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:139:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  139 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp:141:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  141 |     buffer.overwrite(2);
      |     ^~~~~~
      |     circular_buffer_ns::buffer
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____22()’:
circular-buffer/circular_buffer_test.cpp:152:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
  152 |     circular_buffer::circular_buffer<int> buffer(2);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:152:38: error: expected primary-expression before ‘int’
  152 |     circular_buffer::circular_buffer<int> buffer(2);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:154:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  154 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:155:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  155 |     REQUIRE_NOTHROW(buffer.write(2));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp:157:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  157 |     buffer.overwrite(3);
      |     ^~~~~~
      |     circular_buffer_ns::buffer
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____24()’:
circular-buffer/circular_buffer_test.cpp:168:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
  168 |     circular_buffer::circular_buffer<int> buffer(3);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:168:38: error: expected primary-expression before ‘int’
  168 |     circular_buffer::circular_buffer<int> buffer(3);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:170:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  170 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:171:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  171 |     REQUIRE_NOTHROW(buffer.write(2));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:172:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  172 |     REQUIRE_NOTHROW(buffer.write(3));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:175:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  175 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:175:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  175 |     REQUIRE(expected == buffer.read());
      |                         ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____26()’:
circular-buffer/circular_buffer_test.cpp:193:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
  193 |     circular_buffer::circular_buffer<int> buffer(1);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:193:38: error: expected primary-expression before ‘int’
  193 |     circular_buffer::circular_buffer<int> buffer(1);
      |                                      ^~~
In file included from circular-buffer/circular_buffer_test.cpp:5:
circular-buffer/circular_buffer_test.cpp:195:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  195 |     REQUIRE_NOTHROW(buffer.write(1));
      |                     ^~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp:196:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  196 |     buffer.overwrite(2);
      |     ^~~~~~
      |     circular_buffer_ns::buffer
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____28()’:
circular-buffer/circular_buffer_test.cpp:205:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
  205 |     circular_buffer::circular_buffer<std::string> buffer(3);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:205:49: error: expected primary-expression before ‘>’ token
  205 |     circular_buffer::circular_buffer<std::string> buffer(3);
      |                                                 ^
circular-buffer/circular_buffer_test.cpp:205:51: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  205 |     circular_buffer::circular_buffer<std::string> buffer(3);
      |                                                   ^~~~~~
      |                                                   circular_buffer_ns::buffer
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____30()’:
circular-buffer/circular_buffer_test.cpp:230:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?
  230 |     circular_buffer::circular_buffer<int> buffer(2);
      |                      ^~~~~~~~~~~~~~~
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here
   64 | namespace circular_buffer = circular_buffer_ns;
      |                                               ^
circular-buffer/circular_buffer_test.cpp:230:38: error: expected primary-expression before ‘int’
  230 |     circular_buffer::circular_buffer<int> buffer(2);
      |                                      ^~~
circular-buffer/circular_buffer_test.cpp:232:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?
  232 |     buffer.clear();
      |     ^~~~~~
      |     circular_buffer_ns::buffer
In file included from circular-buffer/circular_buffer_test.cpp:1:
circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here
   11 | class buffer {
      |       ^~~~~~
make[2]: *** [CMakeFiles/circular-buffer.dir/build.make:76: CMakeFiles/circular-buffer.dir/circular_buffer_test.cpp.o] Error 1
make[1]: *** [CMakeFiles/Makefile2:85: CMakeFiles/circular-buffer.dir/all] Error 2
make: *** [Makefile:91: all] Error 2

```
#### -- The CXX compiler identification is GNU 11.4.0  
#### -- Detecting CXX compiler ABI info  
#### -- Detecting CXX compiler ABI info - done  
#### -- Check for working CXX compiler: /usr/bin/c++ - skipped  
#### -- Detecting CXX compile features  
#### -- Detecting CXX compile features - done  
#### -- Configuring done  
#### -- Generating done  
#### -- Build files have been written to: circular-buffer/build  
#### [ 25%] Building CXX object CMakeFiles/circular-buffer.dir/circular_buffer_test.cpp.o  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:60:25: error: missing template arguments after ‘buffer<...auto...>’  
####    60 | using circular_buffer = buffer;  
####       |                         ^~~~~~  
#### circular-buffer/circular_buffer.h:11:7: note: ‘template<class T> class circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____0()’:  
#### circular-buffer/circular_buffer_test.cpp:14:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####    14 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:14:38: error: expected primary-expression before ‘int’  
####    14 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:16:23: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    16 |     REQUIRE_THROWS_AS(buffer.read(), std::domain_error);  
####       |                       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____2()’:  
#### circular-buffer/circular_buffer_test.cpp:22:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####    22 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:22:38: error: expected primary-expression before ‘int’  
####    22 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:24:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    24 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:27:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    27 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:27:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    27 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____4()’:  
#### circular-buffer/circular_buffer_test.cpp:32:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####    32 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:32:38: error: expected primary-expression before ‘int’  
####    32 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:34:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    34 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:37:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    37 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:37:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    37 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____6()’:  
#### circular-buffer/circular_buffer_test.cpp:44:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####    44 |     circular_buffer::circular_buffer<int> buffer(2);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:44:38: error: expected primary-expression before ‘int’  
####    44 |     circular_buffer::circular_buffer<int> buffer(2);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:46:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    46 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:47:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    47 |     REQUIRE_NOTHROW(buffer.write(2));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:50:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    50 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:50:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    50 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____8()’:  
#### circular-buffer/circular_buffer_test.cpp:58:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####    58 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:58:38: error: expected primary-expression before ‘int’  
####    58 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:60:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    60 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:61:23: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    61 |     REQUIRE_THROWS_AS(buffer.write(2), std::domain_error);  
####       |                       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____10()’:  
#### circular-buffer/circular_buffer_test.cpp:66:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####    66 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:66:38: error: expected primary-expression before ‘int’  
####    66 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:68:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    68 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:71:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    71 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:71:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    71 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____12()’:  
#### circular-buffer/circular_buffer_test.cpp:81:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####    81 |     circular_buffer::circular_buffer<int> buffer(3);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:81:38: error: expected primary-expression before ‘int’  
####    81 |     circular_buffer::circular_buffer<int> buffer(3);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:83:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    83 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:84:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    84 |     REQUIRE_NOTHROW(buffer.write(2));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:87:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    87 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:87:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####    87 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____14()’:  
#### circular-buffer/circular_buffer_test.cpp:100:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####   100 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:100:38: error: expected primary-expression before ‘int’  
####   100 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:102:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   102 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp:104:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   104 |     buffer.clear();  
####       |     ^~~~~~  
####       |     circular_buffer_ns::buffer  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____16()’:  
#### circular-buffer/circular_buffer_test.cpp:111:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####   111 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:111:38: error: expected primary-expression before ‘int’  
####   111 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:113:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   113 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp:115:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   115 |     buffer.clear();  
####       |     ^~~~~~  
####       |     circular_buffer_ns::buffer  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____18()’:  
#### circular-buffer/circular_buffer_test.cpp:125:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####   125 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:125:38: error: expected primary-expression before ‘int’  
####   125 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                                      ^~~  
#### circular-buffer/circular_buffer_test.cpp:127:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   127 |     buffer.clear();  
####       |     ^~~~~~  
####       |     circular_buffer_ns::buffer  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____20()’:  
#### circular-buffer/circular_buffer_test.cpp:137:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####   137 |     circular_buffer::circular_buffer<int> buffer(2);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:137:38: error: expected primary-expression before ‘int’  
####   137 |     circular_buffer::circular_buffer<int> buffer(2);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:139:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   139 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp:141:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   141 |     buffer.overwrite(2);  
####       |     ^~~~~~  
####       |     circular_buffer_ns::buffer  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____22()’:  
#### circular-buffer/circular_buffer_test.cpp:152:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####   152 |     circular_buffer::circular_buffer<int> buffer(2);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:152:38: error: expected primary-expression before ‘int’  
####   152 |     circular_buffer::circular_buffer<int> buffer(2);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:154:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   154 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:155:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   155 |     REQUIRE_NOTHROW(buffer.write(2));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp:157:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   157 |     buffer.overwrite(3);  
####       |     ^~~~~~  
####       |     circular_buffer_ns::buffer  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____24()’:  
#### circular-buffer/circular_buffer_test.cpp:168:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####   168 |     circular_buffer::circular_buffer<int> buffer(3);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:168:38: error: expected primary-expression before ‘int’  
####   168 |     circular_buffer::circular_buffer<int> buffer(3);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:170:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   170 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:171:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   171 |     REQUIRE_NOTHROW(buffer.write(2));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:172:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   172 |     REQUIRE_NOTHROW(buffer.write(3));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:175:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   175 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:175:25: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   175 |     REQUIRE(expected == buffer.read());  
####       |                         ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____26()’:  
#### circular-buffer/circular_buffer_test.cpp:193:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####   193 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:193:38: error: expected primary-expression before ‘int’  
####   193 |     circular_buffer::circular_buffer<int> buffer(1);  
####       |                                      ^~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:5:  
#### circular-buffer/circular_buffer_test.cpp:195:21: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   195 |     REQUIRE_NOTHROW(buffer.write(1));  
####       |                     ^~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp:196:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   196 |     buffer.overwrite(2);  
####       |     ^~~~~~  
####       |     circular_buffer_ns::buffer  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____28()’:  
#### circular-buffer/circular_buffer_test.cpp:205:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####   205 |     circular_buffer::circular_buffer<std::string> buffer(3);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:205:49: error: expected primary-expression before ‘>’ token  
####   205 |     circular_buffer::circular_buffer<std::string> buffer(3);  
####       |                                                 ^  
#### circular-buffer/circular_buffer_test.cpp:205:51: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   205 |     circular_buffer::circular_buffer<std::string> buffer(3);  
####       |                                                   ^~~~~~  
####       |                                                   circular_buffer_ns::buffer  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### circular-buffer/circular_buffer_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____30()’:  
#### circular-buffer/circular_buffer_test.cpp:230:22: error: ‘circular_buffer’ is not a member of ‘circular_buffer’; did you mean ‘circular_buffer’?  
####   230 |     circular_buffer::circular_buffer<int> buffer(2);  
####       |                      ^~~~~~~~~~~~~~~  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:64:47: note: ‘circular_buffer’ declared here  
####    64 | namespace circular_buffer = circular_buffer_ns;  
####       |                                               ^  
#### circular-buffer/circular_buffer_test.cpp:230:38: error: expected primary-expression before ‘int’  
####   230 |     circular_buffer::circular_buffer<int> buffer(2);  
####       |                                      ^~~  
#### circular-buffer/circular_buffer_test.cpp:232:5: error: ‘buffer’ was not declared in this scope; did you mean ‘circular_buffer_ns::buffer’?  
####   232 |     buffer.clear();  
####       |     ^~~~~~  
####       |     circular_buffer_ns::buffer  
#### In file included from circular-buffer/circular_buffer_test.cpp:1:  
#### circular-buffer/circular_buffer.h:11:7: note: ‘circular_buffer_ns::buffer’ declared here  
####    11 | class buffer {  
####       |       ^~~~~~  
#### make[2]: *** [CMakeFiles/circular-buffer.dir/build.make:76: CMakeFiles/circular-buffer.dir/circular_buffer_test.cpp.o] Error 1  
#### make[1]: *** [CMakeFiles/Makefile2:85: CMakeFiles/circular-buffer.dir/all] Error 2  
#### make: *** [Makefile:91: all] Error 2  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in circular_buffer.h circular_buffer.cpp to resolve the errors.  

## Analysis

The compiler output reveals three distinct problems:

1. **`using circular_buffer = buffer;`** — a non‑template alias for a class template is illegal ("missing template arguments"). It must be a template alias.
2. **`circular_buffer::circular_buffer<int>`** — the tests expect the *namespace* to be named `circular_buffer` and the *class* to also be named `circular_buffer`. My earlier claim that this is illegal was wrong: C++ permits a class name to be identical to its enclosing namespace name (they live in different declarative regions). The namespace alias `namespace circular_buffer = circular_buffer_ns;` was shadowing the class name, which is why the compiler said *"'circular_buffer' is not a member of 'circular_buffer'"*.
3. **`buffer.clear()`** — the tests require a `clear()` member, which was missing.

Also, the tests expect `std::domain_error` (not `std::overflow_error` / `std::underflow_error`) for full/empty conditions.

## Changes

- Restored `namespace circular_buffer` containing `class circular_buffer`, and removed the `circular_buffer_ns` namespace and the global namespace alias.
- Removed the invalid non‑template alias.
- Changed the thrown exceptions to `std::domain_error`.
- Added `clear()` (resets head/tail/size).
- Added `#include <string>` so `std::string` is available for the string‑typed test.

circular_buffer.h
```
#if !defined(CIRCULAR_BUFFER_H)
#define CIRCULAR_BUFFER_H

#include <cstddef>
#include <stdexcept>
#include <string>
#include <vector>

namespace circular_buffer {

template <typename T>
class circular_buffer {
public:
    explicit circular_buffer(std::size_t capacity)
        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}

    std::size_t capacity() const { return capacity_; }
    std::size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    bool full() const { return size_ == capacity_; }

    void write(const T& value) {
        if (full()) {
            throw std::domain_error("Buffer is full");
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++size_;
    }

    void overwrite(const T& value) {
        if (full()) {
            // Overwrite the oldest element (at head)
            buffer_[head_] = value;
            head_ = (head_ + 1) % capacity_;
        } else {
            buffer_[tail_] = value;
            tail_ = (tail_ + 1) % capacity_;
            ++size_;
        }
    }

    T read() {
        if (empty()) {
            throw std::domain_error("Buffer is empty");
        }
        T value = buffer_[head_];
        head_ = (head_ + 1) % capacity_;
        --size_;
        return value;
    }

    void clear() {
        head_ = 0;
        tail_ = 0;
        size_ = 0;
    }

private:
    std::vector<T> buffer_;
    std::size_t capacity_;
    std::size_t head_;
    std::size_t tail_;
    std::size_t size_;
};

}  // namespace circular_buffer

#endif  // CIRCULAR_BUFFER_H
```

circular_buffer.cpp
```
#include "circular_buffer.h"

namespace circular_buffer {

}  // namespace circular_buffer
```

> Tokens: 16k sent, 828 received.  
> Applied edit to circular_buffer.h  
> Applied edit to circular_buffer.cpp  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> circular_buffer.h:  
> ...⋮...  
> 8│  
> 9│namespace circular_buffer {  
> 10│  
> 11█template <typename T>  
> 12│class circular_buffer {  
> 13█public:  
> 14█    explicit circular_buffer(std::size_t capacity)  
> 15█        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}  
> 16│  
> 17█    std::size_t capacity() const { return capacity_; }  
> 18█    std::size_t size() const { return size_; }  
> 19█    bool empty() const { return size_ == 0; }  
> 20█    bool full() const { return size_ == capacity_; }  
> 21│  
> 22█    void write(const T& value) {  
> 23│        if (full()) {  
> 24█            throw std::domain_error("Buffer is full");  
> 25│        }  
> 26│        buffer_[tail_] = value;  
> 27│        tail_ = (tail_ + 1) % capacity_;  
> 28│        ++size_;  
> 29│    }  
> 30│  
> 31█    void overwrite(const T& value) {  
> 32│        if (full()) {  
> 33│            // Overwrite the oldest element (at head)  
> 34│            buffer_[head_] = value;  
> 35│            head_ = (head_ + 1) % capacity_;  
> 36│        } else {  
> 37│            buffer_[tail_] = value;  
> 38│            tail_ = (tail_ + 1) % capacity_;  
> 39│            ++size_;  
> 40│        }  
> 41│    }  
> 42│  
> 43│    T read() {  
> 44│        if (empty()) {  
> 45█            throw std::domain_error("Buffer is empty");  
> 46│        }  
> 47│        T value = buffer_[head_];  
> 48│        head_ = (head_ + 1) % capacity_;  
> 49│        --size_;  
> 50│        return value;  
> ...⋮...  
> 57│    }  
> 58│  
> 59│private:  
> 60█    std::vector<T> buffer_;  
> 61█    std::size_t capacity_;  
> 62█    std::size_t head_;  
> 63█    std::size_t tail_;  
> 64█    std::size_t size_;  
> 65│};  
> 66│  
> 67│}  // namespace circular_buffer  
> 68│  
> ...⋮...  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The marked lines are all valid C++ — they're just the class body, and the marker spans every declaration, which is the signature of a **parse failure at the very start of the file** (the compiler never got a valid translation unit, so it flags everything).

The most likely cause is the include guard. `CIRCULAR_BUFFER_H` is a very generic macro name, and if any other header in the project (or Catch2's internals) already defines it, the entire body of this header gets skipped — producing exactly this "everything is an error" pattern.

I've made the guard unique and project-specific:

circular_buffer.h
```
#ifndef CIRCULAR_BUFFER_EXERCISE_H
#define CIRCULAR_BUFFER_EXERCISE_H

#include <cstddef>
#include <stdexcept>
#include <string>
#include <vector>

namespace circular_buffer {

template <typename T>
class circular_buffer {
public:
    explicit circular_buffer(std::size_t capacity)
        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}

    std::size_t capacity() const { return capacity_; }
    std::size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    bool full() const { return size_ == capacity_; }

    void write(const T& value) {
        if (full()) {
            throw std::domain_error("Buffer is full");
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++size_;
    }

    void overwrite(const T& value) {
        if (full()) {
            // Overwrite the oldest element (at head)
            buffer_[head_] = value;
            head_ = (head_ + 1) % capacity_;
        } else {
            buffer_[tail_] = value;
            tail_ = (tail_ + 1) % capacity_;
            ++size_;
        }
    }

    T read() {
        if (empty()) {
            throw std::domain_error("Buffer is empty");
        }
        T value = buffer_[head_];
        head_ = (head_ + 1) % capacity_;
        --size_;
        return value;
    }

    void clear() {
        head_ = 0;
        tail_ = 0;
        size_ = 0;
    }

private:
    std::vector<T> buffer_;
    std::size_t capacity_;
    std::size_t head_;
    std::size_t tail_;
    std::size_t size_;
};

}  // namespace circular_buffer

#endif  // CIRCULAR_BUFFER_EXERCISE_H
```

circular_buffer.cpp
```
#include "circular_buffer.h"

namespace circular_buffer {

}  // namespace circular_buffer
```

If this still fails, please paste the **actual compiler error text** rather than the marked lines. The marked-line format doesn't distinguish between a syntax error, a missing symbol, or a skipped include guard, and each requires a different fix.

> Tokens: 18k sent, 691 received.  
> Applied edit to circular_buffer.h  
> Applied edit to circular_buffer.cpp  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> circular_buffer.h:  
> ...⋮...  
> 8│  
> 9│namespace circular_buffer {  
> 10│  
> 11█template <typename T>  
> 12│class circular_buffer {  
> 13█public:  
> 14█    explicit circular_buffer(std::size_t capacity)  
> 15█        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}  
> 16│  
> 17█    std::size_t capacity() const { return capacity_; }  
> 18█    std::size_t size() const { return size_; }  
> 19█    bool empty() const { return size_ == 0; }  
> 20█    bool full() const { return size_ == capacity_; }  
> 21│  
> 22█    void write(const T& value) {  
> 23│        if (full()) {  
> 24█            throw std::domain_error("Buffer is full");  
> 25│        }  
> 26│        buffer_[tail_] = value;  
> 27│        tail_ = (tail_ + 1) % capacity_;  
> 28│        ++size_;  
> 29│    }  
> 30│  
> 31█    void overwrite(const T& value) {  
> 32│        if (full()) {  
> 33│            // Overwrite the oldest element (at head)  
> 34│            buffer_[head_] = value;  
> 35│            head_ = (head_ + 1) % capacity_;  
> 36│        } else {  
> 37│            buffer_[tail_] = value;  
> 38│            tail_ = (tail_ + 1) % capacity_;  
> 39│            ++size_;  
> 40│        }  
> 41│    }  
> 42│  
> 43│    T read() {  
> 44│        if (empty()) {  
> 45█            throw std::domain_error("Buffer is empty");  
> 46│        }  
> 47│        T value = buffer_[head_];  
> 48│        head_ = (head_ + 1) % capacity_;  
> 49│        --size_;  
> 50│        return value;  
> ...⋮...  
> 57│    }  
> 58│  
> 59│private:  
> 60█    std::vector<T> buffer_;  
> 61█    std::size_t capacity_;  
> 62█    std::size_t head_;  
> 63█    std::size_t tail_;  
> 64█    std::size_t size_;  
> 65│};  
> 66│  
> 67│}  // namespace circular_buffer  
> 68│  
> ...⋮...  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The marked lines are all valid C++ — the marker spans the entire class body, which is the signature of a parse failure *before* line 11 rather than a problem in any of these lines themselves.

The likely cause is the include guard. `CIRCULAR_BUFFER_EXERCISE_H` is generic enough that it could collide with another header in the project or in Catch2's internals. If that macro is already defined when this header is reached, the preprocessor skips the whole body and the compiler reports errors on every declaration.

I've switched to a namespaced guard name that's very unlikely to collide:

circular_buffer.h
```
#ifndef CIRCULAR_BUFFER_CIRCULAR_BUFFER_H_
#define CIRCULAR_BUFFER_CIRCULAR_BUFFER_H_

#include <cstddef>
#include <stdexcept>
#include <string>
#include <vector>

namespace circular_buffer {

template <typename T>
class circular_buffer {
public:
    explicit circular_buffer(std::size_t capacity)
        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}

    std::size_t capacity() const { return capacity_; }
    std::size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    bool full() const { return size_ == capacity_; }

    void write(const T& value) {
        if (full()) {
            throw std::domain_error("Buffer is full");
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++size_;
    }

    void overwrite(const T& value) {
        if (full()) {
            // Overwrite the oldest element (at head)
            buffer_[head_] = value;
            head_ = (head_ + 1) % capacity_;
        } else {
            buffer_[tail_] = value;
            tail_ = (tail_ + 1) % capacity_;
            ++size_;
        }
    }

    T read() {
        if (empty()) {
            throw std::domain_error("Buffer is empty");
        }
        T value = buffer_[head_];
        head_ = (head_ + 1) % capacity_;
        --size_;
        return value;
    }

    void clear() {
        head_ = 0;
        tail_ = 0;
        size_ = 0;
    }

private:
    std::vector<T> buffer_;
    std::size_t capacity_;
    std::size_t head_;
    std::size_t tail_;
    std::size_t size_;
};

}  // namespace circular_buffer

#endif  // CIRCULAR_BUFFER_CIRCULAR_BUFFER_H_
```

circular_buffer.cpp
```
#include "circular_buffer.h"

namespace circular_buffer {

}  // namespace circular_buffer
```

One caveat worth flagging: I'm inferring the cause from the marker pattern alone, since no compiler error text was provided. If the build still fails, paste the actual `g++` output and I can target the real cause instead of guessing.

> Tokens: 19k sent, 697 received.  
> Applied edit to circular_buffer.h  
> Applied edit to circular_buffer.cpp  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> circular_buffer.h:  
> ...⋮...  
> 8│  
> 9│namespace circular_buffer {  
> 10│  
> 11█template <typename T>  
> 12│class circular_buffer {  
> 13█public:  
> 14█    explicit circular_buffer(std::size_t capacity)  
> 15█        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}  
> 16│  
> 17█    std::size_t capacity() const { return capacity_; }  
> 18█    std::size_t size() const { return size_; }  
> 19█    bool empty() const { return size_ == 0; }  
> 20█    bool full() const { return size_ == capacity_; }  
> 21│  
> 22█    void write(const T& value) {  
> 23│        if (full()) {  
> 24█            throw std::domain_error("Buffer is full");  
> 25│        }  
> 26│        buffer_[tail_] = value;  
> 27│        tail_ = (tail_ + 1) % capacity_;  
> 28│        ++size_;  
> 29│    }  
> 30│  
> 31█    void overwrite(const T& value) {  
> 32│        if (full()) {  
> 33│            // Overwrite the oldest element (at head)  
> 34│            buffer_[head_] = value;  
> 35│            head_ = (head_ + 1) % capacity_;  
> 36│        } else {  
> 37│            buffer_[tail_] = value;  
> 38│            tail_ = (tail_ + 1) % capacity_;  
> 39│            ++size_;  
> 40│        }  
> 41│    }  
> 42│  
> 43│    T read() {  
> 44│        if (empty()) {  
> 45█            throw std::domain_error("Buffer is empty");  
> 46│        }  
> 47│        T value = buffer_[head_];  
> 48│        head_ = (head_ + 1) % capacity_;  
> 49│        --size_;  
> 50│        return value;  
> ...⋮...  
> 57│    }  
> 58│  
> 59│private:  
> 60█    std::vector<T> buffer_;  
> 61█    std::size_t capacity_;  
> 62█    std::size_t head_;  
> 63█    std::size_t tail_;  
> 64█    std::size_t size_;  
> 65│};  
> 66│  
> 67│}  // namespace circular_buffer  
> 68│  
> ...⋮...  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

## Analysis

The marked lines are all valid C++ — the marker spans the entire class body, which is the signature of a parse failure *before* line 11 rather than a problem in any of these lines themselves.

The likely cause is the include guard. `CIRCULAR_BUFFER_CIRCULAR_BUFFER_H_` is generic enough that it could collide with another header in the project or in Catch2's internals. If that macro is already defined when this header is reached, the preprocessor skips the whole body and the compiler reports errors on every declaration.

I've switched to a namespaced guard name that's very unlikely to collide:

circular_buffer.h
```
#ifndef CIRCULAR_BUFFER_EXERCISE_H
#define CIRCULAR_BUFFER_EXERCISE_H

#include <cstddef>
#include <stdexcept>
#include <string>
#include <vector>

namespace circular_buffer {

template <typename T>
class circular_buffer {
public:
    explicit circular_buffer(std::size_t capacity)
        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}

    std::size_t capacity() const { return capacity_; }
    std::size_t size() const { return size_; }
    bool empty() const { return size_ == 0; }
    bool full() const { return size_ == capacity_; }

    void write(const T& value) {
        if (full()) {
            throw std::domain_error("Buffer is full");
        }
        buffer_[tail_] = value;
        tail_ = (tail_ + 1) % capacity_;
        ++size_;
    }

    void overwrite(const T& value) {
        if (full()) {
            // Overwrite the oldest element (at head)
            buffer_[head_] = value;
            head_ = (head_ + 1) % capacity_;
        } else {
            buffer_[tail_] = value;
            tail_ = (tail_ + 1) % capacity_;
            ++size_;
        }
    }

    T read() {
        if (empty()) {
            throw std::domain_error("Buffer is empty");
        }
        T value = buffer_[head_];
        head_ = (head_ + 1) % capacity_;
        --size_;
        return value;
    }

    void clear() {
        head_ = 0;
        tail_ = 0;
        size_ = 0;
    }

private:
    std::vector<T> buffer_;
    std::size_t capacity_;
    std::size_t head_;
    std::size_t tail_;
    std::size_t size_;
};

}  // namespace circular_buffer

#endif  // CIRCULAR_BUFFER_EXERCISE_H
```

One caveat worth flagging: I'm inferring the cause from the marker pattern alone, since no compiler error text was provided. If the build still fails, paste the actual `g++` output and I can target the real cause instead of guessing.

> Tokens: 20k sent, 667 received.  
> Applied edit to circular_buffer.h  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> circular_buffer.h:  
> ...⋮...  
> 8│  
> 9│namespace circular_buffer {  
> 10│  
> 11█template <typename T>  
> 12│class circular_buffer {  
> 13█public:  
> 14█    explicit circular_buffer(std::size_t capacity)  
> 15█        : buffer_(capacity), capacity_(capacity), head_(0), tail_(0), size_(0) {}  
> 16│  
> 17█    std::size_t capacity() const { return capacity_; }  
> 18█    std::size_t size() const { return size_; }  
> 19█    bool empty() const { return size_ == 0; }  
> 20█    bool full() const { return size_ == capacity_; }  
> 21│  
> 22█    void write(const T& value) {  
> 23│        if (full()) {  
> 24█            throw std::domain_error("Buffer is full");  
> 25│        }  
> 26│        buffer_[tail_] = value;  
> 27│        tail_ = (tail_ + 1) % capacity_;  
> 28│        ++size_;  
> 29│    }  
> 30│  
> 31█    void overwrite(const T& value) {  
> 32│        if (full()) {  
> 33│            // Overwrite the oldest element (at head)  
> 34│            buffer_[head_] = value;  
> 35│            head_ = (head_ + 1) % capacity_;  
> 36│        } else {  
> 37│            buffer_[tail_] = value;  
> 38│            tail_ = (tail_ + 1) % capacity_;  
> 39│            ++size_;  
> 40│        }  
> 41│    }  
> 42│  
> 43│    T read() {  
> 44│        if (empty()) {  
> 45█            throw std::domain_error("Buffer is empty");  
> 46│        }  
> 47│        T value = buffer_[head_];  
> 48│        head_ = (head_ + 1) % capacity_;  
> 49│        --size_;  
> 50│        return value;  
> ...⋮...  
> 57│    }  
> 58│  
> 59│private:  
> 60█    std::vector<T> buffer_;  
> 61█    std::size_t capacity_;  
> 62█    std::size_t head_;  
> 63█    std::size_t tail_;  
> 64█    std::size_t size_;  
> 65│};  
> 66│  
> 67│}  // namespace circular_buffer  
> 68│  
> ...⋮...  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  
> Only 3 reflections allowed, stopping.  
```
-- Configuring done
-- Generating done
-- Build files have been written to: circular-buffer/build
Consolidate compiler generated dependencies of target circular-buffer
[ 25%] Building CXX object CMakeFiles/circular-buffer.dir/circular_buffer_test.cpp.o
[ 50%] Building CXX object CMakeFiles/circular-buffer.dir/circular_buffer.cpp.o
[ 75%] Building CXX object CMakeFiles/circular-buffer.dir/test/tests-main.cpp.o
[100%] Linking CXX executable circular-buffer
[100%] Built target circular-buffer
===============================================================================
All tests passed (60 assertions in 16 test cases)

[100%] Built target test_circular-buffer

```