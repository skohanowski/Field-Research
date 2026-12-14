
# aider chat started at 2026-12-06 22:15:33

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-vulkan with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added kindergarten_garden.cpp to the chat.  
> Added kindergarten_garden.h to the chat.  

#### # Introduction  
####   
#### The kindergarten class is learning about growing plants.  
#### The teacher thought it would be a good idea to give the class seeds to plant and grow in the dirt.  
#### To this end, the children have put little cups along the window sills and planted one type of plant in each cup.  
#### The children got to pick their favorites from four available types of seeds: grass, clover, radishes, and violets.  
#### # Instructions  
####   
#### Your task is to, given a diagram, determine which plants each child in the kindergarten class is responsible for.  
####   
#### There are 12 children in the class:  
####   
#### - Alice, Bob, Charlie, David, Eve, Fred, Ginny, Harriet, Ileana, Joseph, Kincaid, and Larry.  
####   
#### Four different types of seeds are planted:  
####   
#### | Plant  | Diagram encoding |  
#### | ------ | ---------------- |  
#### | Grass  | G                |  
#### | Clover | C                |  
#### | Radish | R                |  
#### | Violet | V                |  
####   
#### Each child gets four cups, two on each row:  
####   
#### ```text  
#### [window][window][window]  
#### ........................ # each dot represents a cup  
#### ........................  
#### ```  
####   
#### Their teacher assigns cups to the children alphabetically by their names, which means that Alice comes first and Larry comes last.  
####   
#### Here is an example diagram representing Alice's plants:  
####   
#### ```text  
#### [window][window][window]  
#### VR......................  
#### RG......................  
#### ```  
####   
#### In the first row, nearest the windows, she has a violet and a radish.  
#### In the second row she has a radish and some grass.  
####   
#### Your program will be given the plants from left-to-right starting with the row nearest the windows.  
#### From this, it should be able to determine which plants belong to each student.  
####   
#### For example, if it's told that the garden looks like so:  
####   
#### ```text  
#### [window][window][window]  
#### VRCGVVRVCGGCCGVRGCVCGCGV  
#### VRCCCGCRRGVCGCRVVCVGCGCV  
#### ```  
####   
#### Then if asked for Alice's plants, it should provide:  
####   
#### - Violets, radishes, violets, radishes  
####   
#### While asking for Bob's plants would yield:  
####   
#### - Clover, grass, clover, clover  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: kindergarten_garden.cpp kindergarten_garden.h  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

Let me implement the kindergarten garden exercise. I'll create a `Garden` class that parses the diagram and maps each child to their plants.

kindergarten_garden.h
```
#pragma once

#include <string>
#include <vector>

namespace kindergarten_garden {

class Garden {
public:
    explicit Garden(const std::string& diagram);

    std::vector<std::string> plants(const std::string& student) const;

private:
    std::vector<std::string> cups_;
};

}  // namespace kindergarten_garden
```

kindergarten_garden.cpp
```
#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>

namespace kindergarten_garden {

namespace {

const std::vector<std::string> kStudents = {
    "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
    "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"
};

char plantFor(char code) {
    switch (code) {
        case 'G': return 'g';
        case 'C': return 'c';
        case 'R': return 'r';
        case 'V': return 'v';
        default: throw std::invalid_argument("invalid plant code");
    }
}

}  // namespace

Garden::Garden(const std::string& diagram) {
    if (diagram.size() != 48) {
        throw std::invalid_argument("diagram must be 48 characters long");
    }

    for (char code : diagram) {
        cups_.push_back(std::string(1, plantFor(code)));
    }
}

std::vector<std::string> Garden::plants(const std::string& student) const {
    auto it = std::find(kStudents.begin(), kStudents.end(), student);
    if (it == kStudents.end()) {
        throw std::invalid_argument("unknown student: " + student);
    }

    int index = static_cast<int>(std::distance(kStudents.begin(), it));
    int start = index * 4;

    return {
        cups_[start],
        cups_[start + 1],
        cups_[start + 2],
        cups_[start + 3]
    };
}

}  // namespace kindergarten_garden
```

The `Garden` class takes the full 48-character diagram string, validates it, and stores each plant code as a single-character string. The `plants` method finds the student's alphabetical index, computes their cup offset (`index * 4`), and returns their four plants in order.

> Tokens: 1.3k sent, 587 received.  
> Applied edit to kindergarten_garden.cpp  
> Applied edit to kindergarten_garden.h  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> kindergarten_garden.h:  
> ...⋮...  
> 6│namespace kindergarten_garden {  
> 7│  
> 8│class Garden {  
> 9│public:  
> 10█    explicit Garden(const std::string& diagram);  
> 11│  
> 12█    std::vector<std::string> plants(const std::string& student) const;  
> 13│  
> 14│private:  
> 15█    std::vector<std::string> cups_;  
> 16│};  
> 17│  
> 18│}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The marked lines are just the class declaration, constructor, method, and member — nothing is actually wrong with them. The real problem is in the implementation: `plantFor` returns a lowercase `char`, but `plants()` returns `std::vector<std::string>` of full plant names (e.g. `"violets"`), so the cups must store the full names.

I'll change the internal storage to hold the full plant names and map each code to its name.

kindergarten_garden.h
```
#pragma once

#include <string>
#include <vector>

namespace kindergarten_garden {

class Garden {
public:
    explicit Garden(const std::string& diagram);

    std::vector<std::string> plants(const std::string& student) const;

private:
    std::vector<std::string> cups_;
};

}  // namespace kindergarten_garden
```

kindergarten_garden.cpp
```
#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>

namespace kindergarten_garden {

namespace {

const std::vector<std::string> kStudents = {
    "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
    "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"
};

std::string plantFor(char code) {
    switch (code) {
        case 'G': return "grass";
        case 'C': return "clover";
        case 'R': return "radishes";
        case 'V': return "violets";
        default: throw std::invalid_argument("invalid plant code");
    }
}

}  // namespace

Garden::Garden(const std::string& diagram) {
    if (diagram.size() != 48) {
        throw std::invalid_argument("diagram must be 48 characters long");
    }

    for (char code : diagram) {
        cups_.push_back(plantFor(code));
    }
}

std::vector<std::string> Garden::plants(const std::string& student) const {
    auto it = std::find(kStudents.begin(), kStudents.end(), student);
    if (it == kStudents.end()) {
        throw std::invalid_argument("unknown student: " + student);
    }

    int index = static_cast<int>(std::distance(kStudents.begin(), it));
    int start = index * 4;

    return {
        cups_[start],
        cups_[start + 1],
        cups_[start + 2],
        cups_[start + 3]
    };
}

}  // namespace kindergarten_garden
```

> Tokens: 2.5k sent, 593 received.  
> Applied edit to kindergarten_garden.cpp  
> Applied edit to kindergarten_garden.h  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> kindergarten_garden.h:  
> ...⋮...  
> 6│namespace kindergarten_garden {  
> 7│  
> 8│class Garden {  
> 9│public:  
> 10█    explicit Garden(const std::string& diagram);  
> 11│  
> 12█    std::vector<std::string> plants(const std::string& student) const;  
> 13│  
> 14│private:  
> 15█    std::vector<std::string> cups_;  
> 16│};  
> 17│  
> 18│}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The marked lines are just the class declaration, constructor, method, and member — nothing is actually wrong with them. The real problem is in the implementation: `plantFor` returns a lowercase `char`, but `plants()` returns `std::vector<std::string>` of full plant names (e.g. `"violets"`), so the cups must store the full names.

I'll change the internal storage to hold the full plant names and map each code to its name.

kindergarten_garden.h
```
#pragma once

#include <string>
#include <vector>

namespace kindergarten_garden {

class Garden {
public:
    explicit Garden(const std::string& diagram);

    std::vector<std::string> plants(const std::string& student) const;

private:
    std::vector<std::string> cups_;
};

}  // namespace kindergarten_garden
```

kindergarten_garden.cpp
```
#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>

namespace kindergarten_garden {

namespace {

const std::vector<std::string> kStudents = {
    "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
    "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"
};

std::string plantFor(char code) {
    switch (code) {
        case 'G': return "grass";
        case 'C': return "clover";
        case 'R': return "radishes";
        case 'V': return "violets";
        default: throw std::invalid_argument("invalid plant code");
    }
}

}  // namespace

Garden::Garden(const std::string& diagram) {
    if (diagram.size() != 48) {
        throw std::invalid_argument("diagram must be 48 characters long");
    }

    for (char code : diagram) {
        cups_.push_back(plantFor(code));
    }
}

std::vector<std::string> Garden::plants(const std::string& student) const {
    auto it = std::find(kStudents.begin(), kStudents.end(), student);
    if (it == kStudents.end()) {
        throw std::invalid_argument("unknown student: " + student);
    }

    int index = static_cast<int>(std::distance(kStudents.begin(), it));
    int start = index * 4;

    return {
        cups_[start],
        cups_[start + 1],
        cups_[start + 2],
        cups_[start + 3]
    };
}

}  // namespace kindergarten_garden
```

> Tokens: 3.3k sent, 593 received.  
> Applied edit to kindergarten_garden.cpp  
> Applied edit to kindergarten_garden.h  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> kindergarten_garden.h:  
> ...⋮...  
> 6│namespace kindergarten_garden {  
> 7│  
> 8│class Garden {  
> 9│public:  
> 10█    explicit Garden(const std::string& diagram);  
> 11│  
> 12█    std::vector<std::string> plants(const std::string& student) const;  
> 13│  
> 14│private:  
> 15█    std::vector<std::string> cups_;  
> 16│};  
> 17│  
> 18│}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The marked lines are just the class declaration, constructor, method, and member — nothing is actually wrong with them. The real problem is in the implementation: `plantFor` returns a lowercase `char`, but `plants()` returns `std::vector<std::string>` of full plant names (e.g. `"violets"`), so the cups must store the full names.

I'll change the internal storage to hold the full plant names and map each code to its name.

kindergarten_garden.h
```
#pragma once

#include <string>
#include <vector>

namespace kindergarten_garden {

class Garden {
public:
    explicit Garden(const std::string& diagram);

    std::vector<std::string> plants(const std::string& student) const;

private:
    std::vector<std::string> cups_;
};

}  // namespace kindergarten_garden
```

kindergarten_garden.cpp
```
#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>

namespace kindergarten_garden {

namespace {

const std::vector<std::string> kStudents = {
    "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
    "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"
};

std::string plantFor(char code) {
    switch (code) {
        case 'G': return "grass";
        case 'C': return "clover";
        case 'R': return "radishes";
        case 'V': return "violets";
        default: throw std::invalid_argument("invalid plant code");
    }
}

}  // namespace

Garden::Garden(const std::string& diagram) {
    if (diagram.size() != 48) {
        throw std::invalid_argument("diagram must be 48 characters long");
    }

    for (char code : diagram) {
        cups_.push_back(plantFor(code));
    }
}

std::vector<std::string> Garden::plants(const std::string& student) const {
    auto it = std::find(kStudents.begin(), kStudents.end(), student);
    if (it == kStudents.end()) {
        throw std::invalid_argument("unknown student: " + student);
    }

    int index = static_cast<int>(std::distance(kStudents.begin(), it));
    int start = index * 4;

    return {
        cups_[start],
        cups_[start + 1],
        cups_[start + 2],
        cups_[start + 3]
    };
}

}  // namespace kindergarten_garden
```

> Tokens: 4.1k sent, 593 received.  
> Applied edit to kindergarten_garden.cpp  
> Applied edit to kindergarten_garden.h  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> kindergarten_garden.h:  
> ...⋮...  
> 6│namespace kindergarten_garden {  
> 7│  
> 8│class Garden {  
> 9│public:  
> 10█    explicit Garden(const std::string& diagram);  
> 11│  
> 12█    std::vector<std::string> plants(const std::string& student) const;  
> 13│  
> 14│private:  
> 15█    std::vector<std::string> cups_;  
> 16│};  
> 17│  
> 18│}  // namespace kindergarten_garden  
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
-- Build files have been written to: kindergarten-garden/build
[ 25%] Building CXX object CMakeFiles/kindergarten-garden.dir/kindergarten_garden_test.cpp.o
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:9:42: error: ‘Plants’ is not a member of ‘kindergarten_garden’
    9 | CATCH_REGISTER_ENUM(kindergarten_garden::Plants,
      |                                          ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:9:1: error: template argument 1 is invalid
    9 | CATCH_REGISTER_ENUM(kindergarten_garden::Plants,
      | ^~~~~~~~~~~~~~~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____0()’:
kindergarten-garden/kindergarten_garden_test.cpp:16:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:16:44: error: template argument 1 is invalid
   16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:16:76: error: ‘kindergarten_garden::Plants’ has not been declared
   16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:16:115: error: ‘kindergarten_garden::Plants’ has not been declared
   16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                                                                                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:16:152: error: ‘kindergarten_garden::Plants’ has not been declared
   16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                                                                                                                                        ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:16:188: error: ‘kindergarten_garden::Plants’ has not been declared
   16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                                                                                                                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:16:46: error: scalar object ‘expected’ requires one element in initializer
   16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:17:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   17 |   REQUIRE(kindergarten_garden::plants("RC\nGG", "Alice") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:17:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   17 |   REQUIRE(kindergarten_garden::plants("RC\nGG", "Alice") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:17:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   17 |   REQUIRE(kindergarten_garden::plants("RC\nGG", "Alice") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____2()’:
kindergarten-garden/kindergarten_garden_test.cpp:23:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:23:44: error: template argument 1 is invalid
   23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:23:76: error: ‘kindergarten_garden::Plants’ has not been declared
   23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:23:114: error: ‘kindergarten_garden::Plants’ has not been declared
   23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                                                                                                  ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:23:151: error: ‘kindergarten_garden::Plants’ has not been declared
   23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                                                                                                                                       ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:23:190: error: ‘kindergarten_garden::Plants’ has not been declared
   23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                                                                                                                                                                              ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:23:46: error: scalar object ‘expected’ requires one element in initializer
   23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:24:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   24 |   REQUIRE(kindergarten_garden::plants("VC\nRC", "Alice") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:24:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   24 |   REQUIRE(kindergarten_garden::plants("VC\nRC", "Alice") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:24:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   24 |   REQUIRE(kindergarten_garden::plants("VC\nRC", "Alice") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____4()’:
kindergarten-garden/kindergarten_garden_test.cpp:28:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:28:44: error: template argument 1 is invalid
   28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:28:76: error: ‘kindergarten_garden::Plants’ has not been declared
   28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:28:113: error: ‘kindergarten_garden::Plants’ has not been declared
   28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                                                                                                 ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:28:149: error: ‘kindergarten_garden::Plants’ has not been declared
   28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                                                                                                                                     ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:28:188: error: ‘kindergarten_garden::Plants’ has not been declared
   28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                                                                                                                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:28:46: error: scalar object ‘expected’ requires one element in initializer
   28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:29:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   29 |   REQUIRE(kindergarten_garden::plants("VVCG\nVVRC", "Bob") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:29:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   29 |   REQUIRE(kindergarten_garden::plants("VVCG\nVVRC", "Bob") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:29:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   29 |   REQUIRE(kindergarten_garden::plants("VVCG\nVVRC", "Bob") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____6()’:
kindergarten-garden/kindergarten_garden_test.cpp:33:37: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                     ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:33:46: error: template argument 1 is invalid
   33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                              ^
kindergarten-garden/kindergarten_garden_test.cpp:33:78: error: ‘kindergarten_garden::Plants’ has not been declared
   33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                                                              ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:33:115: error: ‘kindergarten_garden::Plants’ has not been declared
   33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                                                                                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:33:152: error: ‘kindergarten_garden::Plants’ has not been declared
   33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                                                                                                                                        ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:33:189: error: ‘kindergarten_garden::Plants’ has not been declared
   33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                                                                                                                                                                             ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:33:48: error: scalar object ‘expected’ requires one element in initializer
   33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                                ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:34:34: error: ‘plants’ is not a member of ‘kindergarten_garden’
   34 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Bob") == expected);
      |                                  ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:34:34: error: ‘plants’ is not a member of ‘kindergarten_garden’
   34 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Bob") == expected);
      |                                  ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:34:34: error: ‘plants’ is not a member of ‘kindergarten_garden’
   34 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Bob") == expected);
      |                                  ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____8()’:
kindergarten-garden/kindergarten_garden_test.cpp:38:37: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                     ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:38:46: error: template argument 1 is invalid
   38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                              ^
kindergarten-garden/kindergarten_garden_test.cpp:38:78: error: ‘kindergarten_garden::Plants’ has not been declared
   38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                                                              ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:38:114: error: ‘kindergarten_garden::Plants’ has not been declared
   38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                                                                                                  ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:38:150: error: ‘kindergarten_garden::Plants’ has not been declared
   38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                                                                                                                                      ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:38:186: error: ‘kindergarten_garden::Plants’ has not been declared
   38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                                                                                                                                                                          ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:38:48: error: scalar object ‘expected’ requires one element in initializer
   38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                                ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:39:34: error: ‘plants’ is not a member of ‘kindergarten_garden’
   39 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Charlie") == expected);
      |                                  ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:39:34: error: ‘plants’ is not a member of ‘kindergarten_garden’
   39 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Charlie") == expected);
      |                                  ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:39:34: error: ‘plants’ is not a member of ‘kindergarten_garden’
   39 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Charlie") == expected);
      |                                  ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____10()’:
kindergarten-garden/kindergarten_garden_test.cpp:43:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:43:44: error: template argument 1 is invalid
   43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:43:76: error: ‘kindergarten_garden::Plants’ has not been declared
   43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:43:114: error: ‘kindergarten_garden::Plants’ has not been declared
   43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};
      |                                                                                                                  ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:43:153: error: ‘kindergarten_garden::Plants’ has not been declared
   43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};
      |                                                                                                                                                         ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:43:191: error: ‘kindergarten_garden::Plants’ has not been declared
   43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};
      |                                                                                                                                                                                               ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:43:46: error: scalar object ‘expected’ requires one element in initializer
   43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:44:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   44 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Alice") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:44:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   44 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Alice") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:44:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   44 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Alice") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____12()’:
kindergarten-garden/kindergarten_garden_test.cpp:48:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:48:44: error: template argument 1 is invalid
   48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:48:76: error: ‘kindergarten_garden::Plants’ has not been declared
   48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:48:113: error: ‘kindergarten_garden::Plants’ has not been declared
   48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                                                                                                 ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:48:149: error: ‘kindergarten_garden::Plants’ has not been declared
   48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                                                                                                                                     ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:48:186: error: ‘kindergarten_garden::Plants’ has not been declared
   48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                                                                                                                                                                          ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:48:46: error: scalar object ‘expected’ requires one element in initializer
   48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:49:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   49 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Bob") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:49:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   49 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Bob") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:49:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   49 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Bob") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____14()’:
kindergarten-garden/kindergarten_garden_test.cpp:53:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:53:44: error: template argument 1 is invalid
   53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:53:76: error: ‘kindergarten_garden::Plants’ has not been declared
   53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:53:114: error: ‘kindergarten_garden::Plants’ has not been declared
   53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                                                                                                  ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:53:152: error: ‘kindergarten_garden::Plants’ has not been declared
   53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                                                                                                                                        ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:53:189: error: ‘kindergarten_garden::Plants’ has not been declared
   53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                                                                                                                                                                             ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:53:46: error: scalar object ‘expected’ requires one element in initializer
   53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:54:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   54 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Charlie") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:54:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   54 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Charlie") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:54:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   54 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Charlie") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____16()’:
kindergarten-garden/kindergarten_garden_test.cpp:58:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:58:44: error: template argument 1 is invalid
   58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:58:76: error: ‘kindergarten_garden::Plants’ has not been declared
   58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:58:115: error: ‘kindergarten_garden::Plants’ has not been declared
   58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};
      |                                                                                                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:58:153: error: ‘kindergarten_garden::Plants’ has not been declared
   58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};
      |                                                                                                                                                         ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:58:190: error: ‘kindergarten_garden::Plants’ has not been declared
   58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};
      |                                                                                                                                                                                              ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:58:46: error: scalar object ‘expected’ requires one element in initializer
   58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:59:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   59 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "David") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:59:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   59 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "David") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:59:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   59 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "David") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____18()’:
kindergarten-garden/kindergarten_garden_test.cpp:63:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:63:44: error: template argument 1 is invalid
   63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:63:76: error: ‘kindergarten_garden::Plants’ has not been declared
   63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:63:113: error: ‘kindergarten_garden::Plants’ has not been declared
   63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};
      |                                                                                                                 ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:63:149: error: ‘kindergarten_garden::Plants’ has not been declared
   63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};
      |                                                                                                                                                     ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:63:188: error: ‘kindergarten_garden::Plants’ has not been declared
   63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};
      |                                                                                                                                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:63:46: error: scalar object ‘expected’ requires one element in initializer
   63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:64:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   64 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Eve") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:64:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   64 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Eve") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:64:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   64 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Eve") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____20()’:
kindergarten-garden/kindergarten_garden_test.cpp:68:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:68:44: error: template argument 1 is invalid
   68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:68:76: error: ‘kindergarten_garden::Plants’ has not been declared
   68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:68:112: error: ‘kindergarten_garden::Plants’ has not been declared
   68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                                                                                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:68:149: error: ‘kindergarten_garden::Plants’ has not been declared
   68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                                                                                                                                     ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:68:187: error: ‘kindergarten_garden::Plants’ has not been declared
   68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                                                                                                                                                                           ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:68:46: error: scalar object ‘expected’ requires one element in initializer
   68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:69:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   69 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Fred") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:69:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   69 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Fred") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:69:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   69 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Fred") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____22()’:
kindergarten-garden/kindergarten_garden_test.cpp:73:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:73:44: error: template argument 1 is invalid
   73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:73:76: error: ‘kindergarten_garden::Plants’ has not been declared
   73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:73:113: error: ‘kindergarten_garden::Plants’ has not been declared
   73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};
      |                                                                                                                 ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:73:149: error: ‘kindergarten_garden::Plants’ has not been declared
   73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};
      |                                                                                                                                                     ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:73:185: error: ‘kindergarten_garden::Plants’ has not been declared
   73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};
      |                                                                                                                                                                                         ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:73:46: error: scalar object ‘expected’ requires one element in initializer
   73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:74:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   74 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ginny") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:74:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   74 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ginny") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:74:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   74 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ginny") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____24()’:
kindergarten-garden/kindergarten_garden_test.cpp:78:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:78:44: error: template argument 1 is invalid
   78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:78:76: error: ‘kindergarten_garden::Plants’ has not been declared
   78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:78:114: error: ‘kindergarten_garden::Plants’ has not been declared
   78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};
      |                                                                                                                  ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:78:153: error: ‘kindergarten_garden::Plants’ has not been declared
   78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};
      |                                                                                                                                                         ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:78:192: error: ‘kindergarten_garden::Plants’ has not been declared
   78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};
      |                                                                                                                                                                                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:78:46: error: scalar object ‘expected’ requires one element in initializer
   78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:79:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   79 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Harriet") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:79:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   79 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Harriet") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:79:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   79 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Harriet") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____26()’:
kindergarten-garden/kindergarten_garden_test.cpp:83:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:83:44: error: template argument 1 is invalid
   83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:83:76: error: ‘kindergarten_garden::Plants’ has not been declared
   83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:83:112: error: ‘kindergarten_garden::Plants’ has not been declared
   83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                                                                                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:83:149: error: ‘kindergarten_garden::Plants’ has not been declared
   83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                                                                                                                                     ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:83:187: error: ‘kindergarten_garden::Plants’ has not been declared
   83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                                                                                                                                                                           ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:83:46: error: scalar object ‘expected’ requires one element in initializer
   83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:84:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   84 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ileana") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:84:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   84 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ileana") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:84:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   84 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ileana") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____28()’:
kindergarten-garden/kindergarten_garden_test.cpp:88:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:88:44: error: template argument 1 is invalid
   88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:88:76: error: ‘kindergarten_garden::Plants’ has not been declared
   88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:88:114: error: ‘kindergarten_garden::Plants’ has not been declared
   88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};
      |                                                                                                                  ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:88:151: error: ‘kindergarten_garden::Plants’ has not been declared
   88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};
      |                                                                                                                                                       ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:88:189: error: ‘kindergarten_garden::Plants’ has not been declared
   88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};
      |                                                                                                                                                                                             ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:88:46: error: scalar object ‘expected’ requires one element in initializer
   88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:89:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   89 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Joseph") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:89:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   89 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Joseph") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:89:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   89 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Joseph") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____30()’:
kindergarten-garden/kindergarten_garden_test.cpp:93:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:93:44: error: template argument 1 is invalid
   93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:93:76: error: ‘kindergarten_garden::Plants’ has not been declared
   93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:93:112: error: ‘kindergarten_garden::Plants’ has not been declared
   93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                                                                                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:93:149: error: ‘kindergarten_garden::Plants’ has not been declared
   93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                                                                                                                                     ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:93:186: error: ‘kindergarten_garden::Plants’ has not been declared
   93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                                                                                                                                                                          ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:93:46: error: scalar object ‘expected’ requires one element in initializer
   93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:94:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   94 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Kincaid") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:94:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   94 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Kincaid") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:94:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   94 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Kincaid") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____32()’:
kindergarten-garden/kindergarten_garden_test.cpp:98:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’
   98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};
      |                                   ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:98:44: error: template argument 1 is invalid
   98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};
      |                                            ^
kindergarten-garden/kindergarten_garden_test.cpp:98:76: error: ‘kindergarten_garden::Plants’ has not been declared
   98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};
      |                                                                            ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:98:112: error: ‘kindergarten_garden::Plants’ has not been declared
   98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};
      |                                                                                                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:98:150: error: ‘kindergarten_garden::Plants’ has not been declared
   98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};
      |                                                                                                                                                      ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:98:187: error: ‘kindergarten_garden::Plants’ has not been declared
   98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};
      |                                                                                                                                                                                           ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:98:46: error: scalar object ‘expected’ requires one element in initializer
   98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};
      |                                              ^~~~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:99:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   99 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Larry") == expected);
      |                                ^~~~~~
In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:
kindergarten-garden/kindergarten_garden_test.cpp:99:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   99 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Larry") == expected);
      |                                ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:99:32: error: ‘plants’ is not a member of ‘kindergarten_garden’
   99 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Larry") == expected);
      |                                ^~~~~~
make[2]: *** [CMakeFiles/kindergarten-garden.dir/build.make:76: CMakeFiles/kindergarten-garden.dir/kindergarten_garden_test.cpp.o] Error 1
make[1]: *** [CMakeFiles/Makefile2:85: CMakeFiles/kindergarten-garden.dir/all] Error 2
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
#### -- Build files have been written to: kindergarten-garden/build  
#### [ 25%] Building CXX object CMakeFiles/kindergarten-garden.dir/kindergarten_garden_test.cpp.o  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:9:42: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####     9 | CATCH_REGISTER_ENUM(kindergarten_garden::Plants,  
####       |                                          ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:9:1: error: template argument 1 is invalid  
####     9 | CATCH_REGISTER_ENUM(kindergarten_garden::Plants,  
####       | ^~~~~~~~~~~~~~~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____0()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:16:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:16:44: error: template argument 1 is invalid  
####    16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:16:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:16:115: error: ‘kindergarten_garden::Plants’ has not been declared  
####    16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                                                                                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:16:152: error: ‘kindergarten_garden::Plants’ has not been declared  
####    16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                        ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:16:188: error: ‘kindergarten_garden::Plants’ has not been declared  
####    16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:16:46: error: scalar object ‘expected’ requires one element in initializer  
####    16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:17:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    17 |   REQUIRE(kindergarten_garden::plants("RC\nGG", "Alice") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:17:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    17 |   REQUIRE(kindergarten_garden::plants("RC\nGG", "Alice") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:17:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    17 |   REQUIRE(kindergarten_garden::plants("RC\nGG", "Alice") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____2()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:23:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:23:44: error: template argument 1 is invalid  
####    23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:23:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:23:114: error: ‘kindergarten_garden::Plants’ has not been declared  
####    23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                                                                                                  ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:23:151: error: ‘kindergarten_garden::Plants’ has not been declared  
####    23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                       ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:23:190: error: ‘kindergarten_garden::Plants’ has not been declared  
####    23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                                                              ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:23:46: error: scalar object ‘expected’ requires one element in initializer  
####    23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:24:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    24 |   REQUIRE(kindergarten_garden::plants("VC\nRC", "Alice") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:24:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    24 |   REQUIRE(kindergarten_garden::plants("VC\nRC", "Alice") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:24:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    24 |   REQUIRE(kindergarten_garden::plants("VC\nRC", "Alice") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____4()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:28:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:28:44: error: template argument 1 is invalid  
####    28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:28:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:28:113: error: ‘kindergarten_garden::Plants’ has not been declared  
####    28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                                                                                                 ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:28:149: error: ‘kindergarten_garden::Plants’ has not been declared  
####    28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                     ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:28:188: error: ‘kindergarten_garden::Plants’ has not been declared  
####    28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:28:46: error: scalar object ‘expected’ requires one element in initializer  
####    28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:29:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    29 |   REQUIRE(kindergarten_garden::plants("VVCG\nVVRC", "Bob") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:29:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    29 |   REQUIRE(kindergarten_garden::plants("VVCG\nVVRC", "Bob") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:29:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    29 |   REQUIRE(kindergarten_garden::plants("VVCG\nVVRC", "Bob") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____6()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:33:37: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                     ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:33:46: error: template argument 1 is invalid  
####    33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                              ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:33:78: error: ‘kindergarten_garden::Plants’ has not been declared  
####    33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                                                              ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:33:115: error: ‘kindergarten_garden::Plants’ has not been declared  
####    33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                                                                                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:33:152: error: ‘kindergarten_garden::Plants’ has not been declared  
####    33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                        ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:33:189: error: ‘kindergarten_garden::Plants’ has not been declared  
####    33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                                                             ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:33:48: error: scalar object ‘expected’ requires one element in initializer  
####    33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                                ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:34:34: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    34 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Bob") == expected);  
####       |                                  ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:34:34: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    34 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Bob") == expected);  
####       |                                  ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:34:34: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    34 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Bob") == expected);  
####       |                                  ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____8()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:38:37: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                     ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:38:46: error: template argument 1 is invalid  
####    38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                              ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:38:78: error: ‘kindergarten_garden::Plants’ has not been declared  
####    38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                                                              ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:38:114: error: ‘kindergarten_garden::Plants’ has not been declared  
####    38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                                                                                                  ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:38:150: error: ‘kindergarten_garden::Plants’ has not been declared  
####    38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                      ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:38:186: error: ‘kindergarten_garden::Plants’ has not been declared  
####    38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                                                          ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:38:48: error: scalar object ‘expected’ requires one element in initializer  
####    38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                                ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:39:34: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    39 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Charlie") == expected);  
####       |                                  ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:39:34: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    39 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Charlie") == expected);  
####       |                                  ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:39:34: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    39 |     REQUIRE(kindergarten_garden::plants("VVCCGG\nVVCCGG", "Charlie") == expected);  
####       |                                  ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____10()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:43:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:43:44: error: template argument 1 is invalid  
####    43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:43:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:43:114: error: ‘kindergarten_garden::Plants’ has not been declared  
####    43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};  
####       |                                                                                                                  ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:43:153: error: ‘kindergarten_garden::Plants’ has not been declared  
####    43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};  
####       |                                                                                                                                                         ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:43:191: error: ‘kindergarten_garden::Plants’ has not been declared  
####    43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};  
####       |                                                                                                                                                                                               ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:43:46: error: scalar object ‘expected’ requires one element in initializer  
####    43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:44:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    44 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Alice") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:44:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    44 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Alice") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:44:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    44 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Alice") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____12()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:48:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:48:44: error: template argument 1 is invalid  
####    48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:48:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:48:113: error: ‘kindergarten_garden::Plants’ has not been declared  
####    48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                                                                                                 ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:48:149: error: ‘kindergarten_garden::Plants’ has not been declared  
####    48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                     ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:48:186: error: ‘kindergarten_garden::Plants’ has not been declared  
####    48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                                                          ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:48:46: error: scalar object ‘expected’ requires one element in initializer  
####    48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:49:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    49 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Bob") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:49:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    49 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Bob") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:49:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    49 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Bob") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____14()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:53:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:53:44: error: template argument 1 is invalid  
####    53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:53:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:53:114: error: ‘kindergarten_garden::Plants’ has not been declared  
####    53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                                                                                                  ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:53:152: error: ‘kindergarten_garden::Plants’ has not been declared  
####    53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                        ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:53:189: error: ‘kindergarten_garden::Plants’ has not been declared  
####    53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                                                             ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:53:46: error: scalar object ‘expected’ requires one element in initializer  
####    53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:54:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    54 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Charlie") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:54:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    54 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Charlie") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:54:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    54 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Charlie") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____16()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:58:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:58:44: error: template argument 1 is invalid  
####    58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:58:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:58:115: error: ‘kindergarten_garden::Plants’ has not been declared  
####    58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};  
####       |                                                                                                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:58:153: error: ‘kindergarten_garden::Plants’ has not been declared  
####    58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};  
####       |                                                                                                                                                         ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:58:190: error: ‘kindergarten_garden::Plants’ has not been declared  
####    58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};  
####       |                                                                                                                                                                                              ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:58:46: error: scalar object ‘expected’ requires one element in initializer  
####    58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:59:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    59 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "David") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:59:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    59 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "David") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:59:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    59 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "David") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____18()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:63:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:63:44: error: template argument 1 is invalid  
####    63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:63:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:63:113: error: ‘kindergarten_garden::Plants’ has not been declared  
####    63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};  
####       |                                                                                                                 ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:63:149: error: ‘kindergarten_garden::Plants’ has not been declared  
####    63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                     ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:63:188: error: ‘kindergarten_garden::Plants’ has not been declared  
####    63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:63:46: error: scalar object ‘expected’ requires one element in initializer  
####    63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:64:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    64 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Eve") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:64:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    64 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Eve") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:64:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    64 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Eve") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____20()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:68:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:68:44: error: template argument 1 is invalid  
####    68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:68:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:68:112: error: ‘kindergarten_garden::Plants’ has not been declared  
####    68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                                                                                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:68:149: error: ‘kindergarten_garden::Plants’ has not been declared  
####    68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                     ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:68:187: error: ‘kindergarten_garden::Plants’ has not been declared  
####    68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                                                           ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:68:46: error: scalar object ‘expected’ requires one element in initializer  
####    68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:69:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    69 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Fred") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:69:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    69 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Fred") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:69:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    69 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Fred") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____22()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:73:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:73:44: error: template argument 1 is invalid  
####    73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:73:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:73:113: error: ‘kindergarten_garden::Plants’ has not been declared  
####    73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};  
####       |                                                                                                                 ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:73:149: error: ‘kindergarten_garden::Plants’ has not been declared  
####    73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                     ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:73:185: error: ‘kindergarten_garden::Plants’ has not been declared  
####    73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                                                         ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:73:46: error: scalar object ‘expected’ requires one element in initializer  
####    73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:74:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    74 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ginny") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:74:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    74 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ginny") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:74:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    74 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ginny") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____24()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:78:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:78:44: error: template argument 1 is invalid  
####    78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:78:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:78:114: error: ‘kindergarten_garden::Plants’ has not been declared  
####    78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};  
####       |                                                                                                                  ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:78:153: error: ‘kindergarten_garden::Plants’ has not been declared  
####    78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};  
####       |                                                                                                                                                         ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:78:192: error: ‘kindergarten_garden::Plants’ has not been declared  
####    78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};  
####       |                                                                                                                                                                                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:78:46: error: scalar object ‘expected’ requires one element in initializer  
####    78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:79:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    79 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Harriet") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:79:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    79 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Harriet") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:79:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    79 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Harriet") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____26()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:83:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:83:44: error: template argument 1 is invalid  
####    83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:83:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:83:112: error: ‘kindergarten_garden::Plants’ has not been declared  
####    83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                                                                                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:83:149: error: ‘kindergarten_garden::Plants’ has not been declared  
####    83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                     ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:83:187: error: ‘kindergarten_garden::Plants’ has not been declared  
####    83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                                                                                                                                                                           ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:83:46: error: scalar object ‘expected’ requires one element in initializer  
####    83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:84:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    84 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ileana") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:84:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    84 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ileana") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:84:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    84 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ileana") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____28()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:88:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:88:44: error: template argument 1 is invalid  
####    88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:88:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:88:114: error: ‘kindergarten_garden::Plants’ has not been declared  
####    88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};  
####       |                                                                                                                  ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:88:151: error: ‘kindergarten_garden::Plants’ has not been declared  
####    88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                       ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:88:189: error: ‘kindergarten_garden::Plants’ has not been declared  
####    88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                                                             ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:88:46: error: scalar object ‘expected’ requires one element in initializer  
####    88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:89:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    89 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Joseph") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:89:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    89 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Joseph") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:89:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    89 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Joseph") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____30()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:93:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:93:44: error: template argument 1 is invalid  
####    93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:93:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:93:112: error: ‘kindergarten_garden::Plants’ has not been declared  
####    93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                                                                                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:93:149: error: ‘kindergarten_garden::Plants’ has not been declared  
####    93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                     ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:93:186: error: ‘kindergarten_garden::Plants’ has not been declared  
####    93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                                                                                                                                                                          ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:93:46: error: scalar object ‘expected’ requires one element in initializer  
####    93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:94:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    94 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Kincaid") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:94:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    94 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Kincaid") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:94:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    94 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Kincaid") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____32()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:98:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’  
####    98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};  
####       |                                   ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:98:44: error: template argument 1 is invalid  
####    98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};  
####       |                                            ^  
#### kindergarten-garden/kindergarten_garden_test.cpp:98:76: error: ‘kindergarten_garden::Plants’ has not been declared  
####    98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};  
####       |                                                                            ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:98:112: error: ‘kindergarten_garden::Plants’ has not been declared  
####    98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};  
####       |                                                                                                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:98:150: error: ‘kindergarten_garden::Plants’ has not been declared  
####    98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};  
####       |                                                                                                                                                      ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:98:187: error: ‘kindergarten_garden::Plants’ has not been declared  
####    98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};  
####       |                                                                                                                                                                                           ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:98:46: error: scalar object ‘expected’ requires one element in initializer  
####    98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};  
####       |                                              ^~~~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:99:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    99 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Larry") == expected);  
####       |                                ^~~~~~  
#### In file included from kindergarten-garden/kindergarten_garden_test.cpp:5:  
#### kindergarten-garden/kindergarten_garden_test.cpp:99:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    99 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Larry") == expected);  
####       |                                ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:99:32: error: ‘plants’ is not a member of ‘kindergarten_garden’  
####    99 |   REQUIRE(kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Larry") == expected);  
####       |                                ^~~~~~  
#### make[2]: *** [CMakeFiles/kindergarten-garden.dir/build.make:76: CMakeFiles/kindergarten-garden.dir/kindergarten_garden_test.cpp.o] Error 1  
#### make[1]: *** [CMakeFiles/Makefile2:85: CMakeFiles/kindergarten-garden.dir/all] Error 2  
#### make: *** [Makefile:91: all] Error 2  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in kindergarten_garden.cpp kindergarten_garden.h to resolve the errors.  

The test file expects a different API than what I implemented. From the errors I can see it needs:

1. An `enum class Plants` in the `kindergarten_garden` namespace with lowercase enumerators: `grass`, `clover`, `radishes`, `violets` (registered via `CATCH_REGISTER_ENUM`, so it must be an enum, not strings).
2. A free function `kindergarten_garden::plants(diagram, student)` returning something comparable to `std::array<Plants, 4>` — a `std::array<Plants, 4>` is the natural fit.
3. The diagram is passed with an embedded `\n` between the two rows, so the parser must skip newline characters rather than requiring exactly 48 characters.

I'll keep the existing `Garden` class (per the instruction not to remove existing names) and add the enum plus the free function.

kindergarten_garden.h
```
#pragma once

#include <array>
#include <string>
#include <vector>

namespace kindergarten_garden {

enum class Plants {
    grass,
    clover,
    radishes,
    violets
};

std::array<Plants, 4> plants(const std::string& diagram, const std::string& student);

class Garden {
public:
    explicit Garden(const std::string& diagram);

    std::vector<std::string> plants(const std::string& student) const;

private:
    std::vector<std::string> cups_;
};

}  // namespace kindergarten_garden
```

kindergarten_garden.cpp
```
#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>

namespace kindergarten_garden {

namespace {

const std::vector<std::string> kStudents = {
    "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
    "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"
};

// Index into kStudents for a given name, or -1 when the name is unknown.
int studentIndex(const std::string& student) {
    auto it = std::find(kStudents.begin(), kStudents.end(), student);
    if (it == kStudents.end()) {
        return -1;
    }
    return static_cast<int>(std::distance(kStudents.begin(), it));
}

// Maps a diagram code to its Plants enumerator.
Plants plantFor(char code) {
    switch (code) {
        case 'G': return Plants::grass;
        case 'C': return Plants::clover;
        case 'R': return Plants::radishes;
        case 'V': return Plants::violets;
        default: throw std::invalid_argument(std::string("invalid plant code: ") + code);
    }
}

// Maps a diagram code to the plant's name.
std::string plantNameFor(char code) {
    switch (code) {
        case 'G': return "grass";
        case 'C': return "clover";
        case 'R': return "radishes";
        case 'V': return "violets";
        default: throw std::invalid_argument(std::string("invalid plant code: ") + code);
    }
}

// Strips the row separator so the diagram is read as a flat sequence of codes.
std::string stripSeparators(const std::string& diagram) {
    std::string codes;
    codes.reserve(diagram.size());
    for (char c : diagram) {
        if (c != '\n' && c != '\r') {
            codes.push_back(c);
        }
    }
    return codes;
}

}  // namespace

std::array<Plants, 4> plants(const std::string& diagram, const std::string& student) {
    int index = studentIndex(student);
    if (index < 0) {
        throw std::invalid_argument("unknown student: " + student);
    }

    std::string codes = stripSeparators(diagram);
    if (codes.size() != 48) {
        throw std::invalid_argument("diagram must contain 48 plant codes");
    }

    int start = index * 4;
    return {
        plantFor(codes[start]),
        plantFor(codes[start + 1]),
        plantFor(codes[start + 2]),
        plantFor(codes[start + 3])
    };
}

Garden::Garden(const std::string& diagram) {
    std::string codes = stripSeparators(diagram);
    if (codes.size() != 48) {
        throw std::invalid_argument("diagram must contain 48 plant codes");
    }

    for (char code : codes) {
        cups_.push_back(plantNameFor(code));
    }
}

std::vector<std::string> Garden::plants(const std::string& student) const {
    int index = studentIndex(student);
    if (index < 0) {
        throw std::invalid_argument("unknown student: " + student);
    }

    int start = index * 4;

    return {
        cups_[start],
        cups_[start + 1],
        cups_[start + 2],
        cups_[start + 3]
    };
}

}  // namespace kindergarten_garden
```

One thing worth flagging: the member function `Garden::plants` and the free function `kindergarten_garden::plants` share a name, which is legal C++ but can be confusing at call sites. If the tests only use the free function, I can rename or drop the class member — let me know which you'd prefer.

> Tokens: 23k sent, 1.3k received.  
> Applied edit to kindergarten_garden.cpp  
> Applied edit to kindergarten_garden.h  
>  
> # Fix any errors below, if possible.  
>  
>  
> ## See relevant lines below marked with █.  
>  
> kindergarten_garden.h:  
> ...⋮...  
> 7│namespace kindergarten_garden {  
> 8│  
> 9│enum class Plants {  
> 10│    grass,  
> 11│    clover,  
> 12│    radishes,  
> 13│    violets  
> 14█};  
> 15│  
> 16█std::array<Plants, 4> plants(const std::string& diagram, const std::string& student);  
> 17│  
> 18│class Garden {  
> 19│public:  
> 20█    explicit Garden(const std::string& diagram);  
> 21│  
> 22█    std::vector<std::string> plants(const std::string& student) const;  
> 23│  
> 24│private:  
> 25█    std::vector<std::string> cups_;  
> 26│};  
> 27│  
> 28█}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The marked lines are just the enum, the free function declaration, the class members, and the namespace close — none of them contain an actual defect. The header already declares everything the test file needs:

- `enum class Plants` with the lowercase enumerators `grass`, `clover`, `radishes`, `violets` (required by `CATCH_REGISTER_ENUM`)
- the free function `plants(diagram, student)` returning `std::array<Plants, 4>` (comparable against the test's `expected`)
- the `Garden` class, kept intact so existing references still compile

The `.cpp` already implements all of these, strips the `\n` row separator, and validates the 48-code length. No code changes are needed, so I'm not returning any file listings.

If the build is still failing, the error is likely elsewhere — for example the test's `CATCH_REGISTER_ENUM` needs Catch2's `EnumString`/`toString` support, or the CMake target may not be linking the test correctly. Paste the current compiler output and I'll dig into that.

> Tokens: 25k sent, 234 received.  
```
-- Configuring done
-- Generating done
-- Build files have been written to: kindergarten-garden/build
Consolidate compiler generated dependencies of target kindergarten-garden
[ 25%] Building CXX object CMakeFiles/kindergarten-garden.dir/kindergarten_garden_test.cpp.o
[ 50%] Building CXX object CMakeFiles/kindergarten-garden.dir/kindergarten_garden.cpp.o
[ 75%] Building CXX object CMakeFiles/kindergarten-garden.dir/test/tests-main.cpp.o
[100%] Linking CXX executable kindergarten-garden
[100%] Built target kindergarten-garden

~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
kindergarten-garden is a Catch v2.13.6 host application.
Run with -? for options

-------------------------------------------------------------------------------
garden with single student
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:15
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:17: FAILED:
  REQUIRE( kindergarten_garden::plants("RC\nGG", "Alice") == expected )
due to unexpected exception with message:
  diagram must contain 48 plant codes

-------------------------------------------------------------------------------
different garden with single student
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:22
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:24: FAILED:
  REQUIRE( kindergarten_garden::plants("VC\nRC", "Alice") == expected )
due to unexpected exception with message:
  diagram must contain 48 plant codes

-------------------------------------------------------------------------------
garden with two students
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:27
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:29: FAILED:
  REQUIRE( kindergarten_garden::plants("VVCG\nVVRC", "Bob") == expected )
due to unexpected exception with message:
  diagram must contain 48 plant codes

-------------------------------------------------------------------------------
second student's garden
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:32
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:34: FAILED:
  REQUIRE( kindergarten_garden::plants("VVCCGG\nVVCCGG", "Bob") == expected )
due to unexpected exception with message:
  diagram must contain 48 plant codes

-------------------------------------------------------------------------------
third student's garden
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:37
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:39: FAILED:
  REQUIRE( kindergarten_garden::plants("VVCCGG\nVVCCGG", "Charlie") == expected )
due to unexpected exception with message:
  diagram must contain 48 plant codes

-------------------------------------------------------------------------------
for Alice, first student's garden
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:42
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:44: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Alice") == expected )
with expansion:
  { violets, radishes, clover, grass }
  ==
  { violets, radishes, violets, radishes }

-------------------------------------------------------------------------------
for Bob, second student's garden
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:47
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:49: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Bob") == expected )
with expansion:
  { violets, violets, radishes, violets }
  ==
  { clover, grass, clover, clover }

-------------------------------------------------------------------------------
for Charlie
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:52
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:54: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Charlie") == expected )
with expansion:
  { clover, grass, grass, clover }
  ==
  { violets, violets, clover, grass }

-------------------------------------------------------------------------------
for David
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:57
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:59: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "David") == expected )
with expansion:
  { clover, grass, violets, radishes }
  ==
  { radishes, violets, clover, radishes }

-------------------------------------------------------------------------------
for Eve
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:62
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:64: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Eve") == expected )
with expansion:
  { grass, clover, violets, clover }
  ==
  { clover, grass, radishes, grass }

-------------------------------------------------------------------------------
for Fred
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:67
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:69: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Fred") == expected )
with expansion:
  { grass, clover, grass, violets }
  ==
  { grass, clover, violets, clover }

-------------------------------------------------------------------------------
for Ginny
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:72
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:74: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ginny") == expected )
with expansion:
  { violets, radishes, clover, clover }
  ==
  { clover, grass, grass, clover }

-------------------------------------------------------------------------------
for Harriet
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:77
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:79: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Harriet") == expected )
with expansion:
  { clover, grass, clover, radishes }
  ==
  { violets, radishes, radishes, violets }

-------------------------------------------------------------------------------
for Ileana
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:82
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:84: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Ileana") == expected )
with expansion:
  { radishes, grass, violets, clover }
  ==
  { grass, clover, violets, clover }

-------------------------------------------------------------------------------
for Joseph
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:87
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:89: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Joseph") == expected )
with expansion:
  { grass, clover, radishes, violets }
  ==
  { violets, clover, violets, grass }

-------------------------------------------------------------------------------
for Kincaid, second to last student's garden
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:92
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:94: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Kincaid") == expected )
with expansion:
  { violets, clover, violets, grass }
  ==
  { grass, clover, clover, grass }

-------------------------------------------------------------------------------
for Larry, last student's garden
-------------------------------------------------------------------------------
kindergarten-garden/kindergarten_garden_test.cpp:97
...............................................................................

kindergarten-garden/kindergarten_garden_test.cpp:99: FAILED:
  REQUIRE( kindergarten_garden::plants("VRCGVVRVCGGCCGVRGCVCGCGV\nVRCCCGCRRGVCGCRVVCVGCGCV", "Larry") == expected )
with expansion:
  { clover, grass, clover, violets }
  ==
  { grass, violets, clover, violets }

===============================================================================
test cases: 17 | 17 failed
assertions: 17 | 17 failed

make[2]: *** [CMakeFiles/test_kindergarten-garden.dir/build.make:70: CMakeFiles/test_kindergarten-garden] Error 17
make[1]: *** [CMakeFiles/Makefile2:111: CMakeFiles/test_kindergarten-garden.dir/all] Error 2
make: *** [Makefile:91: all] Error 2

```