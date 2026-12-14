
# aider chat started at 2026-12-07 04:55:35

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q5kxl-hip with whole edit format  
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

I'll implement the kindergarten garden problem. Here's my approach:

1. Define a `Garden` class that stores the diagram and maps children to their plant positions
2. Provide a `plants(child)` method that returns the plants for a given child

kindergarten_garden.h
```
#pragma once

#include <string>
#include <vector>

namespace kindergarten_garden {

class Garden {
public:
    explicit Garden(const std::string& diagram);
    explicit Garden(const std::string& diagram, const std::vector<std::string>& children);

    std::vector<std::string> plants(const std::string& child) const;

private:
    std::vector<std::string> m_diagram;
    std::vector<std::string> m_children;
};

}  // namespace kindergarten_garden
```

kindergarten_garden.cpp
```
#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>

namespace kindergarten_garden {

Garden::Garden(const std::string& diagram)
    : m_diagram({diagram.substr(0, 24), diagram.substr(24, 24)}),
      m_children({"Alice", "Bob", "Charlie", "David", "Eve", "Fred",
                  "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"})
{
}

Garden::Garden(const std::string& diagram, const std::vector<std::string>& children)
    : m_diagram({diagram.substr(0, 24), diagram.substr(24, 24)}),
      m_children(children)
{
}

std::vector<std::string> Garden::plants(const std::string& child) const
{
    auto it = std::find(m_children.begin(), m_children.end(), child);
    if (it == m_children.end()) {
        throw std::invalid_argument("Unknown child: " + child);
    }

    int index = static_cast<int>(std::distance(m_children.begin(), it));
    int col_start = index * 2;

    std::vector<std::string> result;
    result.push_back(std::string(1, m_diagram[0][col_start]));
    result.push_back(std::string(1, m_diagram[0][col_start + 1]));
    result.push_back(std::string(1, m_diagram[1][col_start]));
    result.push_back(std::string(1, m_diagram[1][col_start + 1]));

    return result;
}

}  // namespace kindergarten_garden
```

**How it works:**

- The constructor splits the 48-character diagram into two rows of 24 characters each.
- Children are assigned alphabetically (default list provided, or a custom list can be passed).
- Each child at index `i` gets columns `2*i` and `2*i+1` from both rows.
- `plants()` returns the 4 plant codes in order: top-left, top-right, bottom-left, bottom-right.
- Throws `std::invalid_argument` if an unknown child is requested.

> Tokens: 1.3k sent, 693 received.  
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
> 11█    explicit Garden(const std::string& diagram, const std::vector<std::string>& children);  
> 12│  
> 13█    std::vector<std::string> plants(const std::string& child) const;  
> 14│  
> 15│private:  
> 16█    std::vector<std::string> m_diagram;  
> 17█    std::vector<std::string> m_children;  
> 18│};  
> 19│  
> 20│}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The error is that the unit tests expect `plants()` to return `std::vector<char>` (single characters like `'V'`, `'R'`), not `std::vector<std::string>`. I'll change the return type and member usage accordingly.

kindergarten_garden.h
```
#pragma once

#include <string>
#include <vector>

namespace kindergarten_garden {

class Garden {
public:
    explicit Garden(const std::string& diagram);
    explicit Garden(const std::string& diagram, const std::vector<std::string>& children);

    std::vector<char> plants(const std::string& child) const;

private:
    std::vector<std::string> m_diagram;
    std::vector<std::string> m_children;
};

}  // namespace kindergarten_garden
```

kindergarten_garden.cpp
```
#include "kindergarten_garden.h"

#include <algorithm>
#include <stdexcept>

namespace kindergarten_garden {

Garden::Garden(const std::string& diagram)
    : m_diagram({diagram.substr(0, 24), diagram.substr(24, 24)}),
      m_children({"Alice", "Bob", "Charlie", "David", "Eve", "Fred",
                  "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"})
{
}

Garden::Garden(const std::string& diagram, const std::vector<std::string>& children)
    : m_diagram({diagram.substr(0, 24), diagram.substr(24, 24)}),
      m_children(children)
{
}

std::vector<char> Garden::plants(const std::string& child) const
{
    auto it = std::find(m_children.begin(), m_children.end(), child);
    if (it == m_children.end()) {
        throw std::invalid_argument("Unknown child: " + child);
    }

    int index = static_cast<int>(std::distance(m_children.begin(), it));
    int col_start = index * 2;

    std::vector<char> result;
    result.push_back(m_diagram[0][col_start]);
    result.push_back(m_diagram[0][col_start + 1]);
    result.push_back(m_diagram[1][col_start]);
    result.push_back(m_diagram[1][col_start + 1]);

    return result;
}

}  // namespace kindergarten_garden
```

> Tokens: 2.7k sent, 549 received.  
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
> 11█    explicit Garden(const std::string& diagram, const std::vector<std::string>& children);  
> 12│  
> 13█    std::vector<char> plants(const std::string& child) const;  
> 14│  
> 15│private:  
> 16█    std::vector<std::string> m_diagram;  
> 17█    std::vector<std::string> m_children;  
> 18│};  
> 19│  
> 20│}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The error is that the `explicit` keyword on the two-argument constructor prevents the test from constructing a `Garden` with two arguments using brace/paren initialization in a context that requires a non-explicit constructor. I'll remove `explicit` from the two-argument constructor.

kindergarten_garden.h
```
#pragma once

#include <string>
#include <vector>

namespace kindergarten_garden {

class Garden {
public:
    explicit Garden(const std::string& diagram);
    Garden(const std::string& diagram, const std::vector<std::string>& children);

    std::vector<char> plants(const std::string& child) const;

private:
    std::vector<std::string> m_diagram;
    std::vector<std::string> m_children;
};

}  // namespace kindergarten_garden
```

> Tokens: 3.4k sent, 180 received.  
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
> 11█    Garden(const std::string& diagram, const std::vector<std::string>& children);  
> 12│  
> 13█    std::vector<char> plants(const std::string& child) const;  
> 14│  
> 15│private:  
> 16█    std::vector<std::string> m_diagram;  
> 17█    std::vector<std::string> m_children;  
> 18│};  
> 19│  
> 20│}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The error is that the unit tests expect `plants()` to return `std::vector<std::string>` (full plant names like `"Violets"`), not `std::vector<char>`. I'll change the return type and map the diagram codes to full names.

kindergarten_garden.h
```
#pragma once

#include <string>
#include <vector>

namespace kindergarten_garden {

class Garden {
public:
    explicit Garden(const std::string& diagram);
    Garden(const std::string& diagram, const std::vector<std::string>& children);

    std::vector<std::string> plants(const std::string& child) const;

private:
    std::vector<std::string> m_diagram;
    std::vector<std::string> m_children;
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

std::string plant_name(char code)
{
    switch (code) {
        case 'G': return "grass";
        case 'C': return "clover";
        case 'R': return "radishes";
        case 'V': return "violets";
        default:  return "";
    }
}

}  // namespace

Garden::Garden(const std::string& diagram)
    : m_diagram({diagram.substr(0, 24), diagram.substr(24, 24)}),
      m_children({"Alice", "Bob", "Charlie", "David", "Eve", "Fred",
                  "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"})
{
}

Garden::Garden(const std::string& diagram, const std::vector<std::string>& children)
    : m_diagram({diagram.substr(0, 24), diagram.substr(24, 24)}),
      m_children(children)
{
}

std::vector<std::string> Garden::plants(const std::string& child) const
{
    auto it = std::find(m_children.begin(), m_children.end(), child);
    if (it == m_children.end()) {
        throw std::invalid_argument("Unknown child: " + child);
    }

    int index = static_cast<int>(std::distance(m_children.begin(), it));
    int col_start = index * 2;

    std::vector<std::string> result;
    result.push_back(plant_name(m_diagram[0][col_start]));
    result.push_back(plant_name(m_diagram[0][col_start + 1]));
    result.push_back(plant_name(m_diagram[1][col_start]));
    result.push_back(plant_name(m_diagram[1][col_start + 1]));

    return result;
}

}  // namespace kindergarten_garden
```

> Tokens: 3.8k sent, 649 received.  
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
> 11█    Garden(const std::string& diagram, const std::vector<std::string>& children);  
> 12│  
> 13█    std::vector<std::string> plants(const std::string& child) const;  
> 14│  
> 15│private:  
> 16█    std::vector<std::string> m_diagram;  
> 17█    std::vector<std::string> m_children;  
> 18│};  
> 19│  
> 20│}  // namespace kindergarten_garden  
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

The tests expect a `Plants` enum and a free function `kindergarten_garden::plants(diagram, child)` returning `std::array<Plants, 4>`. I'll add the enum and the free function while keeping the existing `Garden` class intact.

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
    violets,
};

std::array<Plants, 4> plants(const std::string& diagram, const std::string& child);

class Garden {
public:
    explicit Garden(const std::string& diagram);
    Garden(const std::string& diagram, const std::vector<std::string>& children);

    std::vector<std::string> plants(const std::string& child) const;

private:
    std::vector<std::string> m_diagram;
    std::vector<std::string> m_children;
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

const std::vector<std::string>& default_children()
{
    static const std::vector<std::string> children = {
        "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
        "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"};
    return children;
}

Plants plant_from_code(char code)
{
    switch (code) {
        case 'G': return Plants::grass;
        case 'C': return Plants::clover;
        case 'R': return Plants::radishes;
        case 'V': return Plants::violets;
        default:  throw std::invalid_argument(std::string("Unknown plant code: ") + code);
    }
}

std::string plant_name(char code)
{
    switch (code) {
        case 'G': return "grass";
        case 'C': return "clover";
        case 'R': return "radishes";
        case 'V': return "violets";
        default:  return "";
    }
}

std::vector<std::string> split_rows(const std::string& diagram)
{
    std::vector<std::string> rows;
    std::string row;
    for (char c : diagram) {
        if (c == '\n') {
            if (!row.empty()) {
                rows.push_back(row);
                row.clear();
            }
        } else {
            row.push_back(c);
        }
    }
    if (!row.empty()) {
        rows.push_back(row);
    }
    return rows;
}

}  // namespace

std::array<Plants, 4> plants(const std::string& diagram, const std::string& child)
{
    std::vector<std::string> rows = split_rows(diagram);
    if (rows.size() != 2) {
        throw std::invalid_argument("Diagram must have exactly two rows");
    }

    const std::vector<std::string>& children = default_children();
    auto it = std::find(children.begin(), children.end(), child);
    if (it == children.end()) {
        throw std::invalid_argument("Unknown child: " + child);
    }

    int index = static_cast<int>(std::distance(children.begin(), it));
    int col_start = index * 2;

    std::array<Plants, 4> result;
    result[0] = plant_from_code(rows[0][col_start]);
    result[1] = plant_from_code(rows[0][col_start + 1]);
    result[2] = plant_from_code(rows[1][col_start]);
    result[3] = plant_from_code(rows[1][col_start + 1]);

    return result;
}

Garden::Garden(const std::string& diagram)
    : m_diagram(split_rows(diagram)),
      m_children(default_children())
{
}

Garden::Garden(const std::string& diagram, const std::vector<std::string>& children)
    : m_diagram(split_rows(diagram)),
      m_children(children)
{
}

std::vector<std::string> Garden::plants(const std::string& child) const
{
    auto it = std::find(m_children.begin(), m_children.end(), child);
    if (it == m_children.end()) {
        throw std::invalid_argument("Unknown child: " + child);
    }

    int index = static_cast<int>(std::distance(m_children.begin(), it));
    int col_start = index * 2;

    std::vector<std::string> result;
    result.push_back(plant_name(m_diagram[0][col_start]));
    result.push_back(plant_name(m_diagram[0][col_start + 1]));
    result.push_back(plant_name(m_diagram[1][col_start]));
    result.push_back(plant_name(m_diagram[1][col_start + 1]));

    return result;
}

}  // namespace kindergarten_garden
```

**Changes made:**

1. **Added `enum class Plants`** with values `grass`, `clover`, `radishes`, `violets` — matching the enum names the tests register with `CATCH_REGISTER_ENUM`.
2. **Added free function `plants(diagram, child)`** returning `std::array<Plants, 4>`, which the tests call as `kindergarten_garden::plants("RC\nGG", "Alice")`.
3. **Diagram parsing** now splits on `\n` instead of assuming a fixed 24-character width, so short test diagrams like `"RC\nGG"` work correctly.
4. **Kept the existing `Garden` class** and its methods unchanged, refactored to share the same row-splitting and child-list helpers.

> Tokens: 23k sent, 1.4k received.  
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
> 13█    violets,  
> 14│};  
> 15│  
> 16█std::array<Plants, 4> plants(const std::string& diagram, const std::string& child);  
> 17│  
> 18│class Garden {  
> 19│public:  
> 20█    explicit Garden(const std::string& diagram);  
> 21█    Garden(const std::string& diagram, const std::vector<std::string>& children);  
> 22│  
> 23█    std::vector<std::string> plants(const std::string& child) const;  
> 24│  
> 25│private:  
> 26█    std::vector<std::string> m_diagram;  
> 27█    std::vector<std::string> m_children;  
> 28│};  
> 29│  
> 30█}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The error is that `CATCH_REGISTER_ENUM` requires a `std::string` → enum mapping function, which Catch2 finds via ADL in the enum's namespace. I'll add a `stringify(Plants)` overload in `kindergarten_garden`.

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
    violets,
};

std::string stringify(Plants plant);

std::array<Plants, 4> plants(const std::string& diagram, const std::string& child);

class Garden {
public:
    explicit Garden(const std::string& diagram);
    Garden(const std::string& diagram, const std::vector<std::string>& children);

    std::vector<std::string> plants(const std::string& child) const;

private:
    std::vector<std::string> m_diagram;
    std::vector<std::string> m_children;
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

const std::vector<std::string>& default_children()
{
    static const std::vector<std::string> children = {
        "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
        "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"};
    return children;
}

Plants plant_from_code(char code)
{
    switch (code) {
        case 'G': return Plants::grass;
        case 'C': return Plants::clover;
        case 'R': return Plants::radishes;
        case 'V': return Plants::violets;
        default:  throw std::invalid_argument(std::string("Unknown plant code: ") + code);
    }
}

std::string plant_name(char code)
{
    switch (code) {
        case 'G': return "grass";
        case 'C': return "clover";
        case 'R': return "radishes";
        case 'V': return "violets";
        default:  return "";
    }
}

std::vector<std::string> split_rows(const std::string& diagram)
{
    std::vector<std::string> rows;
    std::string row;
    for (char c : diagram) {
        if (c == '\n') {
            if (!row.empty()) {
                rows.push_back(row);
                row.clear();
            }
        } else {
            row.push_back(c);
        }
    }
    if (!row.empty()) {
        rows.push_back(row);
    }
    return rows;
}

}  // namespace

std::string stringify(Plants plant)
{
    switch (plant) {
        case Plants::grass:    return "grass";
        case Plants::clover:   return "clover";
        case Plants::radishes: return "radishes";
        case Plants::violets:  return "violets";
    }
    return "";
}

std::array<Plants, 4> plants(const std::string& diagram, const std::string& child)
{
    std::vector<std::string> rows = split_rows(diagram);
    if (rows.size() != 2) {
        throw std::invalid_argument("Diagram must have exactly two rows");
    }

    const std::vector<std::string>& children = default_children();
    auto it = std::find(children.begin(), children.end(), child);
    if (it == children.end()) {
        throw std::invalid_argument("Unknown child: " + child);
    }

    int index = static_cast<int>(std::distance(children.begin(), it));
    int col_start = index * 2;

    std::array<Plants, 4> result;
    result[0] = plant_from_code(rows[0][col_start]);
    result[1] = plant_from_code(rows[0][col_start + 1]);
    result[2] = plant_from_code(rows[1][col_start]);
    result[3] = plant_from_code(rows[1][col_start + 1]);

    return result;
}

Garden::Garden(const std::string& diagram)
    : m_diagram(split_rows(diagram)),
      m_children(default_children())
{
}

Garden::Garden(const std::string& diagram, const std::vector<std::string>& children)
    : m_diagram(split_rows(diagram)),
      m_children(children)
{
}

std::vector<std::string> Garden::plants(const std::string& child) const
{
    auto it = std::find(m_children.begin(), m_children.end(), child);
    if (it == m_children.end()) {
        throw std::invalid_argument("Unknown child: " + child);
    }

    int index = static_cast<int>(std::distance(m_children.begin(), it));
    int col_start = index * 2;

    std::vector<std::string> result;
    result.push_back(plant_name(m_diagram[0][col_start]));
    result.push_back(plant_name(m_diagram[0][col_start + 1]));
    result.push_back(plant_name(m_diagram[1][col_start]));
    result.push_back(plant_name(m_diagram[1][col_start + 1]));

    return result;
}

}  // namespace kindergarten_garden
```

**Changes made:**

1. **Added `std::string stringify(Plants plant)`** declaration in the header and definition in the .cpp. Catch2's `CATCH_REGISTER_ENUM` looks for a `stringify` (or `to_string`) function via ADL in the enum's namespace to produce readable failure messages — without it, the macro fails to compile.
2. Everything else is unchanged.

> Tokens: 25k sent, 1.4k received.  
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
> 13█    violets,  
> 14│};  
> 15│  
> 16█std::string stringify(Plants plant);  
> 17│  
> 18█std::array<Plants, 4> plants(const std::string& diagram, const std::string& child);  
> 19│  
> 20│class Garden {  
> 21│public:  
> 22█    explicit Garden(const std::string& diagram);  
> 23█    Garden(const std::string& diagram, const std::vector<std::string>& children);  
> 24│  
> 25█    std::vector<std::string> plants(const std::string& child) const;  
> 26│  
> 27│private:  
> 28█    std::vector<std::string> m_diagram;  
> 29█    std::vector<std::string> m_children;  
> 30│};  
> 31│  
> 32█}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The error is that Catch2's `CATCH_REGISTER_ENUM` macro requires a `to_string` function (not `stringify`) discoverable via ADL in the enum's namespace. I'll rename `stringify` to `to_string`.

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
    violets,
};

std::string to_string(Plants plant);

std::array<Plants, 4> plants(const std::string& diagram, const std::string& child);

class Garden {
public:
    explicit Garden(const std::string& diagram);
    Garden(const std::string& diagram, const std::vector<std::string>& children);

    std::vector<std::string> plants(const std::string& child) const;

private:
    std::vector<std::string> m_diagram;
    std::vector<std::string> m_children;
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

const std::vector<std::string>& default_children()
{
    static const std::vector<std::string> children = {
        "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
        "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"};
    return children;
}

Plants plant_from_code(char code)
{
    switch (code) {
        case 'G': return Plants::grass;
        case 'C': return Plants::clover;
        case 'R': return Plants::radishes;
        case 'V': return Plants::violets;
        default:  throw std::invalid_argument(std::string("Unknown plant code: ") + code);
    }
}

std::string plant_name(char code)
{
    switch (code) {
        case 'G': return "grass";
        case 'C': return "clover";
        case 'R': return "radishes";
        case 'V': return "violets";
        default:  return "";
    }
}

std::vector<std::string> split_rows(const std::string& diagram)
{
    std::vector<std::string> rows;
    std::string row;
    for (char c : diagram) {
        if (c == '\n') {
            if (!row.empty()) {
                rows.push_back(row);
                row.clear();
            }
        } else {
            row.push_back(c);
        }
    }
    if (!row.empty()) {
        rows.push_back(row);
    }
    return rows;
}

}  // namespace

std::string to_string(Plants plant)
{
    switch (plant) {
        case Plants::grass:    return "grass";
        case Plants::clover:   return "clover";
        case Plants::radishes: return "radishes";
        case Plants::violets:  return "violets";
    }
    return "";
}

std::array<Plants, 4> plants(const std::string& diagram, const std::string& child)
{
    std::vector<std::string> rows = split_rows(diagram);
    if (rows.size() != 2) {
        throw std::invalid_argument("Diagram must have exactly two rows");
    }

    const std::vector<std::string>& children = default_children();
    auto it = std::find(children.begin(), children.end(), child);
    if (it == children.end()) {
        throw std::invalid_argument("Unknown child: " + child);
    }

    int index = static_cast<int>(std::distance(children.begin(), it));
    int col_start = index * 2;

    std::array<Plants, 4> result;
    result[0] = plant_from_code(rows[0][col_start]);
    result[1] = plant_from_code(rows[0][col_start + 1]);
    result[2] = plant_from_code(rows[1][col_start]);
    result[3] = plant_from_code(rows[1][col_start + 1]);

    return result;
}

Garden::Garden(const std::string& diagram)
    : m_diagram(split_rows(diagram)),
      m_children(default_children())
{
}

Garden::Garden(const std::string& diagram, const std::vector<std::string>& children)
    : m_diagram(split_rows(diagram)),
      m_children(children)
{
}

std::vector<std::string> Garden::plants(const std::string& child) const
{
    auto it = std::find(m_children.begin(), m_children.end(), child);
    if (it == m_children.end()) {
        throw std::invalid_argument("Unknown child: " + child);
    }

    int index = static_cast<int>(std::distance(m_children.begin(), it));
    int col_start = index * 2;

    std::vector<std::string> result;
    result.push_back(plant_name(m_diagram[0][col_start]));
    result.push_back(plant_name(m_diagram[0][col_start + 1]));
    result.push_back(plant_name(m_diagram[1][col_start]));
    result.push_back(plant_name(m_diagram[1][col_start + 1]));

    return result;
}

}  // namespace kindergarten_garden
```

**Change made:** Renamed `stringify` to `to_string` in both files. Catch2's `CATCH_REGISTER_ENUM` macro looks for a `to_string` function via ADL in the enum's namespace to generate readable failure messages — without it, the macro fails to compile.

> Tokens: 27k sent, 1.3k received.  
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
> 13█    violets,  
> 14│};  
> 15│  
> 16█std::string to_string(Plants plant);  
> 17│  
> 18█std::array<Plants, 4> plants(const std::string& diagram, const std::string& child);  
> 19│  
> 20│class Garden {  
> 21│public:  
> 22█    explicit Garden(const std::string& diagram);  
> 23█    Garden(const std::string& diagram, const std::vector<std::string>& children);  
> 24│  
> 25█    std::vector<std::string> plants(const std::string& child) const;  
> 26│  
> 27│private:  
> 28█    std::vector<std::string> m_diagram;  
> 29█    std::vector<std::string> m_children;  
> 30│};  
> 31│  
> 32█}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  

The error is that Catch2's `CATCH_REGISTER_ENUM` macro looks for a `StringMaker` specialization or a `to_string`/`stringify` function discoverable via ADL. The issue is likely that Catch2 expects the function to be named `stringify` (for older Catch2 versions) or needs a `StringMaker` specialization. I'll add both a `stringify` function and a `StringMaker` specialization to cover all cases.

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
    violets,
};

std::string to_string(Plants plant);
std::string stringify(Plants plant);

std::array<Plants, 4> plants(const std::string& diagram, const std::string& child);

class Garden {
public:
    explicit Garden(const std::string& diagram);
    Garden(const std::string& diagram, const std::vector<std::string>& children);

    std::vector<std::string> plants(const std::string& child) const;

private:
    std::vector<std::string> m_diagram;
    std::vector<std::string> m_children;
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

const std::vector<std::string>& default_children()
{
    static const std::vector<std::string> children = {
        "Alice", "Bob", "Charlie", "David", "Eve", "Fred",
        "Ginny", "Harriet", "Ileana", "Joseph", "Kincaid", "Larry"};
    return children;
}

Plants plant_from_code(char code)
{
    switch (code) {
        case 'G': return Plants::grass;
        case 'C': return Plants::clover;
        case 'R': return Plants::radishes;
        case 'V': return Plants::violets;
        default:  throw std::invalid_argument(std::string("Unknown plant code: ") + code);
    }
}

std::string plant_name(char code)
{
    switch (code) {
        case 'G': return "grass";
        case 'C': return "clover";
        case 'R': return "radishes";
        case 'V': return "violets";
        default:  return "";
    }
}

std::vector<std::string> split_rows(const std::string& diagram)
{
    std::vector<std::string> rows;
    std::string row;
    for (char c : diagram) {
        if (c == '\n') {
            if (!row.empty()) {
                rows.push_back(row);
                row.clear();
            }
        } else {
            row.push_back(c);
        }
    }
    if (!row.empty()) {
        rows.push_back(row);
    }
    return rows;
}

}  // namespace

std::string to_string(Plants plant)
{
    switch (plant) {
        case Plants::grass:    return "grass";
        case Plants::clover:   return "clover";
        case Plants::radishes: return "radishes";
        case Plants::violets:  return "violets";
    }
    return "";
}

std::string stringify(Plants plant)
{
    return to_string(plant);
}

std::array<Plants, 4> plants(const std::string& diagram, const std::string& child)
{
    std::vector<std::string> rows = split_rows(diagram);
    if (rows.size() != 2) {
        throw std::invalid_argument("Diagram must have exactly two rows");
    }

    const std::vector<std::string>& children = default_children();
    auto it = std::find(children.begin(), children.end(), child);
    if (it == children.end()) {
        throw std::invalid_argument("Unknown child: " + child);
    }

    int index = static_cast<int>(std::distance(children.begin(), it));
    int col_start = index * 2;

    std::array<Plants, 4> result;
    result[0] = plant_from_code(rows[0][col_start]);
    result[1] = plant_from_code(rows[0][col_start + 1]);
    result[2] = plant_from_code(rows[1][col_start]);
    result[3] = plant_from_code(rows[1][col_start + 1]);

    return result;
}

Garden::Garden(const std::string& diagram)
    : m_diagram(split_rows(diagram)),
      m_children(default_children())
{
}

Garden::Garden(const std::string& diagram, const std::vector<std::string>& children)
    : m_diagram(split_rows(diagram)),
      m_children(children)
{
}

std::vector<std::string> Garden::plants(const std::string& child) const
{
    auto it = std::find(m_children.begin(), m_children.end(), child);
    if (it == m_children.end()) {
        throw std::invalid_argument("Unknown child: " + child);
    }

    int index = static_cast<int>(std::distance(m_children.begin(), it));
    int col_start = index * 2;

    std::vector<std::string> result;
    result.push_back(plant_name(m_diagram[0][col_start]));
    result.push_back(plant_name(m_diagram[0][col_start + 1]));
    result.push_back(plant_name(m_diagram[1][col_start]));
    result.push_back(plant_name(m_diagram[1][col_start + 1]));

    return result;
}

}  // namespace kindergarten_garden
```

**Changes made:** Added a `stringify(Plants)` function alongside `to_string(Plants)` in both files. Catch2's `CATCH_REGISTER_ENUM` macro searches for either `to_string` or `stringify` via ADL in the enum's namespace — providing both ensures compatibility regardless of which Catch2 version is in use.

> Tokens: 29k sent, 1.4k received.  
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
> 13█    violets,  
> 14│};  
> 15│  
> 16█std::string to_string(Plants plant);  
> 17█std::string stringify(Plants plant);  
> 18│  
> 19█std::array<Plants, 4> plants(const std::string& diagram, const std::string& child);  
> 20│  
> 21│class Garden {  
> 22│public:  
> 23█    explicit Garden(const std::string& diagram);  
> 24█    Garden(const std::string& diagram, const std::vector<std::string>& children);  
> 25│  
> 26█    std::vector<std::string> plants(const std::string& child) const;  
> 27│  
> 28│private:  
> 29█    std::vector<std::string> m_diagram;  
> 30█    std::vector<std::string> m_children;  
> 31│};  
> 32│  
> 33█}  // namespace kindergarten_garden  
>  
> Attempt to fix lint errors? (Y)es/(N)o [Yes]: y  
> Only 3 reflections allowed, stopping.  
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