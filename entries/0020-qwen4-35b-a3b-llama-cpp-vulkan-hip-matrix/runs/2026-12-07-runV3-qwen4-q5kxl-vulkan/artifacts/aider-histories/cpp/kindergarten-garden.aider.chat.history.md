
# aider chat started at 2026-12-07 01:18:46

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-vulkan with whole edit format  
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
#### Use the above instructions to modify the supplied files: kindergarten_garden.h kindergarten_garden.cpp  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

kindergarten_garden.h
```
#pragma once

#include <string>
#include <vector>

namespace kindergarten_garden {

enum class Plant {
    Grass,
    Clover,
    Radish,
    Violet
};

std::vector<Plant> plants(const std::string& diagram, const std::string& student);

}  // namespace kindergarten_garden
```

kindergarten_garden.cpp
```
#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>

namespace kindergarten_garden {

namespace {

const std::vector<std::string>& students() {
    static const std::vector<std::string> names = {
        "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
        "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"
    };
    return names;
}

Plant plant_from_char(char c) {
    switch (c) {
        case 'G': return Plant::Grass;
        case 'C': return Plant::Clover;
        case 'R': return Plant::Radish;
        case 'V': return Plant::Violet;
        default: throw std::invalid_argument(std::string("Unknown plant code: ") + c);
    }
}

}  // namespace

std::vector<Plant> plants(const std::string& diagram, const std::string& student) {
    const auto& names = students();
    auto it = std::find(names.begin(), names.end(), student);
    if (it == names.end()) {
        throw std::invalid_argument("Unknown student: " + student);
    }

    int index = static_cast<int>(std::distance(names.begin(), it));

    std::vector<Plant> result;
    for (int cup = 0; cup < 4; ++cup) {
        int pos = index * 2 + cup;
        if (pos < static_cast<int>(diagram.size())) {
            result.push_back(plant_from_char(diagram[pos]));
        }
    }

    return result;
}

}  // namespace kindergarten_garden
```

> Tokens: 1.3k sent, 482 received.  
> Applied edit to kindergarten_garden.h  
> Applied edit to kindergarten_garden.cpp  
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
> 8│enum class Plant {  
> 9│    Grass,  
> 10│    Clover,  
> 11│    Radish,  
> 12│    Violet  
> 13█};  
> 14│  
> 15█std::vector<Plant> plants(const std::string& diagram, const std::string& student);  
> 16│  
> 17█}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The marked lines are just the end of the `enum class`, the `plants` declaration, and the namespace close — nothing is wrong there. The real problem is in the implementation: the diagram is two rows of 24 characters, and each child owns 2 cups per row. My previous version indexed the diagram as one flat string (`index * 2 + cup`), which mixes the rows together and gives wrong plants for every child except Alice.

The fix is to split the diagram into its two rows and take `index * 2` and `index * 2 + 1` from each row, in order: row 1 cup 1, row 1 cup 2, row 2 cup 1, row 2 cup 2.

kindergarten_garden.cpp
```
#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>

namespace kindergarten_garden {

namespace {

const std::vector<std::string>& students() {
    static const std::vector<std::string> names = {
        "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
        "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"
    };
    return names;
}

Plant plant_from_char(char c) {
    switch (c) {
        case 'G': return Plant::Grass;
        case 'C': return Plant::Clover;
        case 'R': return Plant::Radish;
        case 'V': return Plant::Violet;
        default: throw std::invalid_argument(std::string("Unknown plant code: ") + c);
    }
}

// Splits the diagram into its two rows, ignoring any whitespace or
// window markers so the caller can pass a raw or pretty-printed diagram.
std::vector<std::string> rows(const std::string& diagram) {
    std::string cleaned;
    for (char c : diagram) {
        if (c == 'G' || c == 'C' || c == 'R' || c == 'V') {
            cleaned.push_back(c);
        }
    }

    std::vector<std::string> result;
    const std::size_t half = cleaned.size() / 2;
    if (half > 0) {
        result.push_back(cleaned.substr(0, half));
        result.push_back(cleaned.substr(half, half));
    }
    return result;
}

}  // namespace

std::vector<Plant> plants(const std::string& diagram, const std::string& student) {
    const auto& names = students();
    auto it = std::find(names.begin(), names.end(), student);
    if (it == names.end()) {
        throw std::invalid_argument("Unknown student: " + student);
    }

    const int index = static_cast<int>(std::distance(names.begin(), it));
    const auto garden = rows(diagram);

    std::vector<Plant> result;
    for (const auto& row : garden) {
        for (int cup = 0; cup < 2; ++cup) {
            const int pos = index * 2 + cup;
            if (pos < static_cast<int>(row.size())) {
                result.push_back(plant_from_char(row[pos]));
            }
        }
    }

    return result;
}

}  // namespace kindergarten_garden
```

With the example diagram, Alice now gets V, R, V, R and Bob gets C, G, C, C, matching the expected output. The header needs no changes.

> Tokens: 2.4k sent, 801 received.  
> Applied edit to kindergarten_garden.cpp  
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
kindergarten-garden/kindergarten_garden_test.cpp:9:42: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
    9 | CATCH_REGISTER_ENUM(kindergarten_garden::Plants,
      |                                          ^~~~~~
kindergarten-garden/kindergarten_garden_test.cpp:9:1: error: template argument 1 is invalid
    9 | CATCH_REGISTER_ENUM(kindergarten_garden::Plants,
      | ^~~~~~~~~~~~~~~~~~~
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____0()’:
kindergarten-garden/kindergarten_garden_test.cpp:16:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____2()’:
kindergarten-garden/kindergarten_garden_test.cpp:23:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____4()’:
kindergarten-garden/kindergarten_garden_test.cpp:28:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____6()’:
kindergarten-garden/kindergarten_garden_test.cpp:33:37: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                     ^~~~~~
      |                                     plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____8()’:
kindergarten-garden/kindergarten_garden_test.cpp:38:37: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};
      |                                     ^~~~~~
      |                                     plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____10()’:
kindergarten-garden/kindergarten_garden_test.cpp:43:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____12()’:
kindergarten-garden/kindergarten_garden_test.cpp:48:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____14()’:
kindergarten-garden/kindergarten_garden_test.cpp:53:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____16()’:
kindergarten-garden/kindergarten_garden_test.cpp:58:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____18()’:
kindergarten-garden/kindergarten_garden_test.cpp:63:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____20()’:
kindergarten-garden/kindergarten_garden_test.cpp:68:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____22()’:
kindergarten-garden/kindergarten_garden_test.cpp:73:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____24()’:
kindergarten-garden/kindergarten_garden_test.cpp:78:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____26()’:
kindergarten-garden/kindergarten_garden_test.cpp:83:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____28()’:
kindergarten-garden/kindergarten_garden_test.cpp:88:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____30()’:
kindergarten-garden/kindergarten_garden_test.cpp:93:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};
      |                                   ^~~~~~
      |                                   plants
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
kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____32()’:
kindergarten-garden/kindergarten_garden_test.cpp:98:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?
   98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};
      |                                   ^~~~~~
      |                                   plants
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
#### kindergarten-garden/kindergarten_garden_test.cpp:9:42: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####     9 | CATCH_REGISTER_ENUM(kindergarten_garden::Plants,  
####       |                                          ^~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp:9:1: error: template argument 1 is invalid  
####     9 | CATCH_REGISTER_ENUM(kindergarten_garden::Plants,  
####       | ^~~~~~~~~~~~~~~~~~~  
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____0()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:16:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    16 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____2()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:23:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    23 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____4()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:28:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    28 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____6()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:33:37: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    33 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                     ^~~~~~  
####       |                                     plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____8()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:38:37: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    38 |     std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass};  
####       |                                     ^~~~~~  
####       |                                     plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____10()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:43:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    43 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____12()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:48:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    48 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____14()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:53:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    53 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____16()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:58:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    58 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::radishes};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____18()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:63:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    63 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::grass};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____20()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:68:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    68 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____22()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:73:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    73 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____24()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:78:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    78 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::radishes, kindergarten_garden::Plants::violets};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____26()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:83:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    83 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____28()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:88:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    88 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::grass};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____30()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:93:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    93 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::grass};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### kindergarten-garden/kindergarten_garden_test.cpp: In function ‘void ____C_A_T_C_H____T_E_S_T____32()’:  
#### kindergarten-garden/kindergarten_garden_test.cpp:98:35: error: ‘Plants’ is not a member of ‘kindergarten_garden’; did you mean ‘plants’?  
####    98 |   std::array<kindergarten_garden::Plants, 4> expected{kindergarten_garden::Plants::grass, kindergarten_garden::Plants::violets, kindergarten_garden::Plants::clover, kindergarten_garden::Plants::violets};  
####       |                                   ^~~~~~  
####       |                                   plants  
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
#### make[2]: *** [CMakeFiles/kindergarten-garden.dir/build.make:76: CMakeFiles/kindergarten-garden.dir/kindergarten_garden_test.cpp.o] Error 1  
#### make[1]: *** [CMakeFiles/Makefile2:85: CMakeFiles/kindergarten-garden.dir/all] Error 2  
#### make: *** [Makefile:91: all] Error 2  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in kindergarten_garden.h kindergarten_garden.cpp to resolve the errors.  

The tests expect the enum to be named `Plants` with lowercase enumerators (`radishes`, `clover`, `grass`, `violets`), and they compare against `std::array<Plants, 4>`, so `plants()` should return that fixed-size array. I renamed the enum and its enumerators, and changed the return type accordingly.

kindergarten_garden.h
```
#pragma once

#include <array>
#include <string>

namespace kindergarten_garden {

enum class Plants {
    grass,
    clover,
    radishes,
    violets
};

std::array<Plants, 4> plants(const std::string& diagram, const std::string& student);

}  // namespace kindergarten_garden
```

kindergarten_garden.cpp
```
#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>

namespace kindergarten_garden {

namespace {

const std::vector<std::string>& students() {
    static const std::vector<std::string> names = {
        "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
        "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"
    };
    return names;
}

Plants plant_from_char(char c) {
    switch (c) {
        case 'G': return Plants::grass;
        case 'C': return Plants::clover;
        case 'R': return Plants::radishes;
        case 'V': return Plants::violets;
        default: throw std::invalid_argument(std::string("Unknown plant code: ") + c);
    }
}

// Splits the diagram into its two rows, ignoring any whitespace or
// window markers so the caller can pass a raw or pretty-printed diagram.
std::vector<std::string> rows(const std::string& diagram) {
    std::string cleaned;
    for (char c : diagram) {
        if (c == 'G' || c == 'C' || c == 'R' || c == 'V') {
            cleaned.push_back(c);
        }
    }

    std::vector<std::string> result;
    const std::size_t half = cleaned.size() / 2;
    if (half > 0) {
        result.push_back(cleaned.substr(0, half));
        result.push_back(cleaned.substr(half, half));
    }
    return result;
}

}  // namespace

std::array<Plants, 4> plants(const std::string& diagram, const std::string& student) {
    const auto& names = students();
    auto it = std::find(names.begin(), names.end(), student);
    if (it == names.end()) {
        throw std::invalid_argument("Unknown student: " + student);
    }

    const int index = static_cast<int>(std::distance(names.begin(), it));
    const auto garden = rows(diagram);

    std::array<Plants, 4> result{};
    int filled = 0;
    for (const auto& row : garden) {
        for (int cup = 0; cup < 2 && filled < 4; ++cup) {
            const int pos = index * 2 + cup;
            if (pos < static_cast<int>(row.size())) {
                result[filled++] = plant_from_char(row[pos]);
            }
        }
    }

    return result;
}

}  // namespace kindergarten_garden
```

Note: `students()` returns `std::vector<std::string>`, so `<vector>` is still needed. It comes in through `<array>`/`<string>` on libstdc++, but to be safe you may prefer adding `#include <vector>` to the .cpp.

> Tokens: 17k sent, 852 received.  
> Applied edit to kindergarten_garden.h  
> Applied edit to kindergarten_garden.cpp  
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
> 8│enum class Plants {  
> 9│    grass,  
> 10│    clover,  
> 11│    radishes,  
> 12│    violets  
> 13█};  
> 14│  
> 15█std::array<Plants, 4> plants(const std::string& diagram, const std::string& student);  
> 16│  
> 17█}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The marked lines in the header are fine — they're just the enum's closing brace, the `plants` declaration, and the namespace close. The actual problem is in the implementation: `kindergarten_garden.cpp` uses `std::vector` but never includes `<vector>`. It only compiled by accident through transitive includes before.

kindergarten_garden.cpp
```
#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>
#include <vector>

namespace kindergarten_garden {

namespace {

const std::vector<std::string>& students() {
    static const std::vector<std::string> names = {
        "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
        "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"
    };
    return names;
}

Plants plant_from_char(char c) {
    switch (c) {
        case 'G': return Plants::grass;
        case 'C': return Plants::clover;
        case 'R': return Plants::radishes;
        case 'V': return Plants::violets;
        default: throw std::invalid_argument(std::string("Unknown plant code: ") + c);
    }
}

// Splits the diagram into its two rows, ignoring any whitespace or
// window markers so the caller can pass a raw or pretty-printed diagram.
std::vector<std::string> rows(const std::string& diagram) {
    std::string cleaned;
    for (char c : diagram) {
        if (c == 'G' || c == 'C' || c == 'R' || c == 'V') {
            cleaned.push_back(c);
        }
    }

    std::vector<std::string> result;
    const std::size_t half = cleaned.size() / 2;
    if (half > 0) {
        result.push_back(cleaned.substr(0, half));
        result.push_back(cleaned.substr(half, half));
    }
    return result;
}

}  // namespace

std::array<Plants, 4> plants(const std::string& diagram, const std::string& student) {
    const auto& names = students();
    auto it = std::find(names.begin(), names.end(), student);
    if (it == names.end()) {
        throw std::invalid_argument("Unknown student: " + student);
    }

    const int index = static_cast<int>(std::distance(names.begin(), it));
    const auto garden = rows(diagram);

    std::array<Plants, 4> result{};
    int filled = 0;
    for (const auto& row : garden) {
        for (int cup = 0; cup < 2 && filled < 4; ++cup) {
            const int pos = index * 2 + cup;
            if (pos < static_cast<int>(row.size())) {
                result[filled++] = plant_from_char(row[pos]);
            }
        }
    }

    return result;
}

}  // namespace kindergarten_garden
```

The header needs no changes.

> Tokens: 18k sent, 709 received.  
> Applied edit to kindergarten_garden.cpp  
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
===============================================================================
All tests passed (17 assertions in 17 test cases)

[100%] Built target test_kindergarten-garden

```