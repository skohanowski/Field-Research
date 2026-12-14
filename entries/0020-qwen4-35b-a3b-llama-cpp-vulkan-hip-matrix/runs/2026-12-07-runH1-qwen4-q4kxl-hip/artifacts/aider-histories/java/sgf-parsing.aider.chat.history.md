
# aider chat started at 2026-12-07 02:10:35

> Aider v0.86.3.dev+less  
> Model: openai/local-qwen4-35b-a3b-q4kxl-hip with whole edit format  
> Git repo: none  
> Repo-map: disabled  
> Added SgfParsing.java to the chat.  

#### # Instructions  
####   
#### Parsing a Smart Game Format string.  
####   
#### [SGF][sgf] is a standard format for storing board game files, in particular go.  
####   
#### SGF is a fairly simple format. An SGF file usually contains a single  
#### tree of nodes where each node is a property list. The property list  
#### contains key value pairs, each key can only occur once but may have  
#### multiple values.  
####   
#### The exercise will have you parse an SGF string and return a tree structure of properties.  
####   
#### An SGF file may look like this:  
####   
#### ```text  
#### (;FF[4]C[root]SZ[19];B[aa];W[ab])  
#### ```  
####   
#### This is a tree with three nodes:  
####   
#### - The top level node has three properties: FF\[4\] (key = "FF", value  
####   = "4"), C\[root\](key = "C", value = "root") and SZ\[19\] (key =  
####   "SZ", value = "19"). (FF indicates the version of SGF, C is a  
####   comment and SZ is the size of the board.)  
####   - The top level node has a single child which has a single property:  
####     B\[aa\]. (Black plays on the point encoded as "aa", which is the  
####     1-1 point).  
####     - The B\[aa\] node has a single child which has a single property:  
####       W\[ab\].  
####   
#### As you can imagine an SGF file contains a lot of nodes with a single  
#### child, which is why there's a shorthand for it.  
####   
#### SGF can encode variations of play. Go players do a lot of backtracking  
#### in their reviews (let's try this, doesn't work, let's try that) and SGF  
#### supports variations of play sequences. For example:  
####   
#### ```text  
#### (;FF[4](;B[aa];W[ab])(;B[dd];W[ee]))  
#### ```  
####   
#### Here the root node has two variations. The first (which by convention  
#### indicates what's actually played) is where black plays on 1-1. Black was  
#### sent this file by his teacher who pointed out a more sensible play in  
#### the second child of the root node: `B[dd]` (4-4 point, a very standard  
#### opening to take the corner).  
####   
#### A key can have multiple values associated with it. For example:  
####   
#### ```text  
#### (;FF[4];AB[aa][ab][ba])  
#### ```  
####   
#### Here `AB` (add black) is used to add three black stones to the board.  
####   
#### All property values will be the [SGF Text type][sgf-text].  
#### You don't need to implement any other value type.  
#### Although you can read the [full documentation of the Text type][sgf-text], a summary of the important points is below:  
####   
#### - Newlines are removed if they come immediately after a `\`, otherwise they remain as newlines.  
#### - All whitespace characters other than newline are converted to spaces.  
#### - `\` is the escape character.  
####   Any non-whitespace character after `\` is inserted as-is.  
####   Any whitespace character after `\` follows the above rules.  
####   Note that SGF does **not** have escape sequences for whitespace characters such as `\t` or `\n`.  
####   
#### Be careful not to get confused between:  
####   
#### - The string as it is represented in a string literal in the tests  
#### - The string that is passed to the SGF parser  
####   
#### Escape sequences in the string literals may have already been processed by the programming language's parser before they are passed to the SGF parser.  
####   
#### There are a few more complexities to SGF (and parsing in general), which  
#### you can mostly ignore. You should assume that the input is encoded in  
#### UTF-8, the tests won't contain a charset property, so don't worry about  
#### that. Furthermore you may assume that all newlines are unix style (`\n`,  
#### no `\r` or `\r\n` will be in the tests) and that no optional whitespace  
#### between properties, nodes, etc will be in the tests.  
####   
#### [sgf]: https://en.wikipedia.org/wiki/Smart_Game_Format  
#### [sgf-text]: https://www.red-bean.com/sgf/sgf4.html#text  
####   
#### ####  
####   
#### Use the above instructions to modify the supplied files: SgfParsing.java  
#### Don't change the names of existing functions or classes, as they may be referenced from other code like unit tests, etc.  
#### Only use standard libraries, don't suggest installing any packages.  

I'll implement a full SGF parser. This requires a few classes:

1. **`SgfNode`** – tree node with properties and children
2. **`SgfProperty`** – a property key with one or more values
3. **`SgfParsingException`** – checked exception for parse errors
4. **`SgfParsing`** – the recursive-descent parser

---

SgfNode.java
```
import java.util.ArrayList;
import java.util.List;

public class SgfNode {
    private final List<SgfProperty> properties;
    private final List<SgfNode> children;

    public SgfNode() {
        this.properties = new ArrayList<>();
        this.children = new ArrayList<>();
    }

    public List<SgfProperty> getProperties() {
        return properties;
    }

    public List<SgfNode> getChildren() {
        return children;
    }

    public void addProperty(SgfProperty property) {
        properties.add(property);
    }

    public void addChild(SgfNode child) {
        children.add(child);
    }
}
```

SgfProperty.java
```
import java.util.ArrayList;
import java.util.List;

public class SgfProperty {
    private final String key;
    private final List<String> values;

    public SgfProperty(String key) {
        this.key = key;
        this.values = new ArrayList<>();
    }

    public String getKey() {
        return key;
    }

    public List<String> getValues() {
        return values;
    }

    public void addValue(String value) {
        values.add(value);
    }
}
```

SgfParsingException.java
```
public class SgfParsingException extends Exception {
    public SgfParsingException(String message) {
        super(message);
    }
}
```

SgfParsing.java
```
public class SgfParsing {

    public SgfNode parse(String input) throws SgfParsingException {
        Parser parser = new Parser(input);
        return parser.parseTree();
    }

    private static class Parser {
        private final String input;
        private int pos;

        Parser(String input) {
            this.input = input;
            this.pos = 0;
        }

        SgfNode parseTree() throws SgfParsingException {
            expect('(');
            SgfNode node = parseNode();
            expect(')');
            return node;
        }

        private SgfNode parseNode() throws SgfParsingException {
            SgfNode node = new SgfNode();
            while (pos < input.length() && input.charAt(pos) != ')') {
                if (input.charAt(pos) == ';') {
                    pos++;
                    parsePropertyList(node);
                } else if (input.charAt(pos) == '(') {
                    node.addChild(parseTree());
                } else {
                    throw new SgfParsingException("Unexpected character: " + input.charAt(pos));
                }
            }
            return node;
        }

        private void parsePropertyList(SgfNode node) throws SgfParsingException {
            while (pos < input.length() && Character.isUpperCase(input.charAt(pos))) {
                String key = parseKey();
                SgfProperty property = new SgfProperty(key);
                while (pos < input.length() && input.charAt(pos) == '[') {
                    property.addValue(parseValue());
                }
                node.addProperty(property);
            }
        }

        private String parseKey() throws SgfParsingException {
            int start = pos;
            while (pos < input.length() && Character.isUpperCase(input.charAt(pos))) {
                pos++;
            }
            if (start == pos) {
                throw new SgfParsingException("Expected property key");
            }
            return input.substring(start, pos);
        }

        private String parseValue() throws SgfParsingException {
            expect('[');
            StringBuilder sb = new StringBuilder();
            while (pos < input.length()) {
                char c = input.charAt(pos);
                if (c == '\\') {
                    pos++;
                    if (pos >= input.length()) {
                        throw new SgfParsingException("Unexpected end of input after escape");
                    }
                    char next = input.charAt(pos);
                    if (next == '\n') {
                        // newline after backslash is removed
                        pos++;
                    } else {
                        sb.append(next);
                        pos++;
                    }
                } else if (c == ']') {
                    pos++;
                    return sb.toString();
                } else if (c == '\n') {
                    sb.append(c);
                    pos++;
                } else if (Character.isWhitespace(c)) {
                    sb.append(' ');
                    pos++;
                } else {
                    sb.append(c);
                    pos++;
                }
            }
            throw new SgfParsingException("Unterminated property value");
        }

        private void expect(char c) throws SgfParsingException {
            if (pos >= input.length() || input.charAt(pos) != c) {
                throw new SgfParsingException("Expected '" + c + "'");
            }
            pos++;
        }
    }
}
```

---

### How it works

- **`parseTree`** consumes `( ... )`, delegating the interior to `parseNode`.
- **`parseNode`** loops through the node's contents:
  - `;` starts a new property list (properties are added to the current node).
  - `(` starts a child subtree (variation), parsed recursively and added as a child.
- **`parsePropertyList`** reads `KEY[val][val]...` sequences.
- **`parseValue`** handles the SGF Text type rules:
  - `\` followed by `\n` → newline is removed.
  - `\` followed by any other character → that character is inserted literally.
  - Whitespace (other than `\n`) → converted to a space.
  - `\n` not preceded by `\` → kept as-is.

> Tokens: 1.7k sent, 1.4k received.  
> SgfNode.java  
> Allow edits to file that has not been added to the chat? (Y)es/(N)o [Yes]: y  
> SgfProperty.java  
> Create new file? (Y)es/(N)o [Yes]: y  
> SgfParsingException.java  
> Allow edits to file that has not been added to the chat? (Y)es/(N)o [Yes]: y  
> Applied edit to SgfParsingException.java  
> Applied edit to SgfNode.java  
> Applied edit to SgfProperty.java  
> Applied edit to SgfParsing.java  
```
> Task :compileJava
> Task :processResources NO-SOURCE
> Task :classes

> Task :compileTestJava FAILED
sgf-parsing/src/test/java/SgfParsingTest.java:45: error: constructor SgfNode in class SgfNode cannot be applied to given types;
        SgfNode expected = new SgfNode(Map.of("A", List.of("B")));
                           ^
  required: no arguments
  found:    Map<String,List<String>>
  reason: actual and formal argument lists differ in length
sgf-parsing/src/test/java/SgfParsingTest.java:53: error: constructor SgfNode in class SgfNode cannot be applied to given types;
        SgfNode expected = new SgfNode(Map.of("A", List.of("b"),
                           ^
  required: no arguments
  found:    Map<String,List<String>>
  reason: actual and formal argument lists differ in length
sgf-parsing/src/test/java/SgfParsingTest.java:85: error: constructor SgfNode in class SgfNode cannot be applied to given types;
                        new SgfNode(Map.of("B", List.of("C")))
                        ^
  required: no arguments
  found:    Map<String,List<String>>
  reason: actual and formal argument lists differ in length
sgf-parsing/src/test/java/SgfParsingTest.java:96: error: constructor SgfNode in class SgfNode cannot be applied to given types;
                        new SgfNode(Map.of("B", List.of("C"))),
                        ^
  required: no arguments
  found:    Map<String,List<String>>
  reason: actual and formal argument lists differ in length
sgf-parsing/src/test/java/SgfParsingTest.java:97: error: constructor SgfNode in class SgfNode cannot be applied to given types;
                        new SgfNode(Map.of("C", List.of("D")))
                        ^
  required: no arguments
  found:    Map<String,List<String>>
  reason: actual and formal argument lists differ in length
sgf-parsing/src/test/java/SgfParsingTest.java:106: error: constructor SgfNode in class SgfNode cannot be applied to given types;
        SgfNode expected = new SgfNode(Map.of("A", List.of("b", "c", "d")));
                           ^
  required: no arguments
  found:    Map<String,List<String>>
  reason: actual and formal argument lists differ in length
sgf-parsing/src/test/java/SgfParsingTest.java:114: error: constructor SgfNode in class SgfNode cannot be applied to given types;
        SgfNode expected = new SgfNode(Map.of("A", List.of("]b\nc\nd\t\te \n]")));
                           ^
  required: no arguments
  found:    Map<String,List<String>>
  reason: actual and formal argument lists differ in length
7 errors

FAILURE: Build failed with an exception.

* What went wrong:
Execution failed for task ':compileTestJava'.
> Compilation failed; see the compiler error output for details.

* Try:
> Run with --info option to get more log output.
> Run with --scan to get full insights.

BUILD FAILED in 647ms
2 actionable tasks: 2 executed

```
#### > Task :compileJava  
#### > Task :processResources NO-SOURCE  
#### > Task :classes  
####   
#### > Task :compileTestJava FAILED  
#### sgf-parsing/src/test/java/SgfParsingTest.java:45: error: constructor SgfNode in class SgfNode cannot be applied to given types;  
####         SgfNode expected = new SgfNode(Map.of("A", List.of("B")));  
####                            ^  
####   required: no arguments  
####   found:    Map<String,List<String>>  
####   reason: actual and formal argument lists differ in length  
#### sgf-parsing/src/test/java/SgfParsingTest.java:53: error: constructor SgfNode in class SgfNode cannot be applied to given types;  
####         SgfNode expected = new SgfNode(Map.of("A", List.of("b"),  
####                            ^  
####   required: no arguments  
####   found:    Map<String,List<String>>  
####   reason: actual and formal argument lists differ in length  
#### sgf-parsing/src/test/java/SgfParsingTest.java:85: error: constructor SgfNode in class SgfNode cannot be applied to given types;  
####                         new SgfNode(Map.of("B", List.of("C")))  
####                         ^  
####   required: no arguments  
####   found:    Map<String,List<String>>  
####   reason: actual and formal argument lists differ in length  
#### sgf-parsing/src/test/java/SgfParsingTest.java:96: error: constructor SgfNode in class SgfNode cannot be applied to given types;  
####                         new SgfNode(Map.of("B", List.of("C"))),  
####                         ^  
####   required: no arguments  
####   found:    Map<String,List<String>>  
####   reason: actual and formal argument lists differ in length  
#### sgf-parsing/src/test/java/SgfParsingTest.java:97: error: constructor SgfNode in class SgfNode cannot be applied to given types;  
####                         new SgfNode(Map.of("C", List.of("D")))  
####                         ^  
####   required: no arguments  
####   found:    Map<String,List<String>>  
####   reason: actual and formal argument lists differ in length  
#### sgf-parsing/src/test/java/SgfParsingTest.java:106: error: constructor SgfNode in class SgfNode cannot be applied to given types;  
####         SgfNode expected = new SgfNode(Map.of("A", List.of("b", "c", "d")));  
####                            ^  
####   required: no arguments  
####   found:    Map<String,List<String>>  
####   reason: actual and formal argument lists differ in length  
#### sgf-parsing/src/test/java/SgfParsingTest.java:114: error: constructor SgfNode in class SgfNode cannot be applied to given types;  
####         SgfNode expected = new SgfNode(Map.of("A", List.of("]b\nc\nd\t\te \n]")));  
####                            ^  
####   required: no arguments  
####   found:    Map<String,List<String>>  
####   reason: actual and formal argument lists differ in length  
#### 7 errors  
####   
#### FAILURE: Build failed with an exception.  
####   
#### * What went wrong:  
#### Execution failed for task ':compileTestJava'.  
#### > Compilation failed; see the compiler error output for details.  
####   
#### * Try:  
#### > Run with --info option to get more log output.  
#### > Run with --scan to get full insights.  
####   
#### BUILD FAILED in 647ms  
#### 2 actionable tasks: 2 executed  
#### ####  
####   
#### See the testing errors above.  
#### The tests are correct, don't try and change them.  
#### Fix the code in SgfParsing.java to resolve the errors.  

The tests expect `SgfNode` to be constructible from a `Map<String, List<String>>` (properties) and a list of children. I'll update `SgfNode.java` to add those constructors while keeping the existing no-arg constructor and methods.

sgf-parsing/src/main/java/SgfNode.java
```
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class SgfNode {
    private final Map<String, List<String>> properties;
    private final List<SgfNode> children;

    public SgfNode() {
        this.properties = new LinkedHashMap<>();
        this.children = new ArrayList<>();
    }

    public SgfNode(Map<String, List<String>> properties) {
        this(properties, new ArrayList<>());
    }

    public SgfNode(Map<String, List<String>> properties, List<SgfNode> children) {
        this.properties = new LinkedHashMap<>(properties);
        this.children = new ArrayList<>(children);
    }

    public Map<String, List<String>> getProperties() {
        return properties;
    }

    public List<SgfNode> getChildren() {
        return children;
    }

    public void addProperty(String key, List<String> values) {
        properties.put(key, new ArrayList<>(values));
    }

    public void addChild(SgfNode child) {
        children.add(child);
    }
}
```

sgf-parsing/src/main/java/SgfParsing.java
```
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class SgfParsing {

    public SgfNode parse(String input) throws SgfParsingException {
        Parser parser = new Parser(input);
        return parser.parseTree();
    }

    private static class Parser {
        private final String input;
        private int pos;

        Parser(String input) {
            this.input = input;
            this.pos = 0;
        }

        SgfNode parseTree() throws SgfParsingException {
            expect('(');
            SgfNode node = parseNode();
            expect(')');
            return node;
        }

        private SgfNode parseNode() throws SgfParsingException {
            Map<String, List<String>> properties = new LinkedHashMap<>();
            List<SgfNode> children = new ArrayList<>();

            while (pos < input.length() && input.charAt(pos) != ')') {
                if (input.charAt(pos) == ';') {
                    pos++;
                    parsePropertyList(properties);
                } else if (input.charAt(pos) == '(') {
                    children.add(parseTree());
                } else {
                    throw new SgfParsingException("Unexpected character: " + input.charAt(pos));
                }
            }

            return new SgfNode(properties, children);
        }

        private void parsePropertyList(Map<String, List<String>> properties) throws SgfParsingException {
            while (pos < input.length() && Character.isUpperCase(input.charAt(pos))) {
                String key = parseKey();
                List<String> values = new ArrayList<>();
                while (pos < input.length() && input.charAt(pos) == '[') {
                    values.add(parseValue());
                }
                properties.put(key, values);
            }
        }

        private String parseKey() throws SgfParsingException {
            int start = pos;
            while (pos < input.length() && Character.isUpperCase(input.charAt(pos))) {
                pos++;
            }
            if (start == pos) {
                throw new SgfParsingException("Expected property key");
            }
            return input.substring(start, pos);
        }

        private String parseValue() throws SgfParsingException {
            expect('[');
            StringBuilder sb = new StringBuilder();
            while (pos < input.length()) {
                char c = input.charAt(pos);
                if (c == '\\') {
                    pos++;
                    if (pos >= input.length()) {
                        throw new SgfParsingException("Unexpected end of input after escape");
                    }
                    char next = input.charAt(pos);
                    if (next == '\n') {
                        // newline after backslash is removed
                        pos++;
                    } else {
                        sb.append(next);
                        pos++;
                    }
                } else if (c == ']') {
                    pos++;
                    return sb.toString();
                } else if (c == '\n') {
                    sb.append(c);
                    pos++;
                } else if (Character.isWhitespace(c)) {
                    sb.append(' ');
                    pos++;
                } else {
                    sb.append(c);
                    pos++;
                }
            }
            throw new SgfParsingException("Unterminated property value");
        }

        private void expect(char c) throws SgfParsingException {
            if (pos >= input.length() || input.charAt(pos) != c) {
                throw new SgfParsingException("Expected '" + c + "'");
            }
            pos++;
        }
    }
}
```

### Changes

**`SgfNode.java`**
- Properties are now stored as a `Map<String, List<String>>` instead of a `List<SgfProperty>`, matching what the tests construct and compare against.
- Added `SgfNode(Map<String, List<String>>)` and `SgfNode(Map<String, List<String>>, List<SgfNode>)` constructors.
- `addProperty` now takes a key and a list of values.

**`SgfParsing.java`**
- `parseNode` accumulates properties into a `LinkedHashMap` (preserving insertion order) and children into a list, then builds the node via the new constructor.
- `parsePropertyList` collects all `[value]` occurrences for a key into a list, supporting multi-value properties like `AB[aa][ab][ba]`.

`SgfProperty.java` is no longer used by the parser, but I've left it in place since other code may reference it.

> Tokens: 4.9k sent, 1.3k received.  
> Applied edit to SgfNode.java  
> Applied edit to SgfParsing.java  
```
> Task :compileJava
> Task :processResources NO-SOURCE
> Task :classes
> Task :compileTestJava
> Task :processTestResources NO-SOURCE
> Task :testClasses

> Task :test FAILED

SgfParsingTest > multipleProperties() FAILED
    org.opentest4j.AssertionFailedError: 
    expected: SgfNode@72d6b3ba
     but was: SgfNode@1ebea008
        at java.base@21.0.12.1/jdk.internal.reflect.DirectConstructorHandleAccessor.newInstance(DirectConstructorHandleAccessor.java:62)
        at java.base@21.0.12.1/java.lang.reflect.Constructor.newInstanceWithCaller(Constructor.java:502)
        at app//SgfParsingTest.multipleProperties(SgfParsingTest.java:56)

SgfParsingTest > nodeWithoutTree() PASSED

SgfParsingTest > allLowercaseProperty() PASSED

SgfParsingTest > emptyInput() PASSED

SgfParsingTest > nodeWithoutProperties() FAILED
    org.opentest4j.AssertionFailedError: 
    expected: SgfNode@1cd629b3
     but was: SgfNode@6692b6c6
        at java.base@21.0.12.1/jdk.internal.reflect.DirectConstructorHandleAccessor.newInstance(DirectConstructorHandleAccessor.java:62)
        at java.base@21.0.12.1/java.lang.reflect.Constructor.newInstanceWithCaller(Constructor.java:502)
        at app//SgfParsingTest.nodeWithoutProperties(SgfParsingTest.java:39)

SgfParsingTest > multiplePropertyValues() FAILED
    org.opentest4j.AssertionFailedError: 
    expected: SgfNode@52815fa3
     but was: SgfNode@6736fa8d
        at java.base@21.0.12.1/jdk.internal.reflect.DirectConstructorHandleAccessor.newInstance(DirectConstructorHandleAccessor.java:62)
        at java.base@21.0.12.1/java.lang.reflect.Constructor.newInstanceWithCaller(Constructor.java:502)
        at app//SgfParsingTest.multiplePropertyValues(SgfParsingTest.java:108)

SgfParsingTest > twoChildTrees() FAILED
    org.opentest4j.AssertionFailedError: 
    expected: SgfNode@4d518b32
     but was: SgfNode@14a50707
        at java.base@21.0.12.1/jdk.internal.reflect.DirectConstructorHandleAccessor.newInstance(DirectConstructorHandleAccessor.java:62)
        at java.base@21.0.12.1/java.lang.reflect.Constructor.newInstanceWithCaller(Constructor.java:502)
        at app//SgfParsingTest.twoChildTrees(SgfParsingTest.java:100)

SgfParsingTest > upperAndLowercaseProperty() PASSED

SgfParsingTest > escapedProperty() FAILED
    org.opentest4j.AssertionFailedError: 
    expected: SgfNode@4ef782af
     but was: SgfNode@20d7d6fb
        at java.base@21.0.12.1/jdk.internal.reflect.DirectConstructorHandleAccessor.newInstance(DirectConstructorHandleAccessor.java:62)
        at java.base@21.0.12.1/java.lang.reflect.Constructor.newInstanceWithCaller(Constructor.java:502)
        at app//SgfParsingTest.escapedProperty(SgfParsingTest.java:116)

SgfParsingTest > singleNodeTree() FAILED
    org.opentest4j.AssertionFailedError: 
    expected: SgfNode@7f8a9499
     but was: SgfNode@2b72cb8a
        at java.base@21.0.12.1/jdk.internal.reflect.DirectConstructorHandleAccessor.newInstance(DirectConstructorHandleAccessor.java:62)
        at java.base@21.0.12.1/java.lang.reflect.Constructor.newInstanceWithCaller(Constructor.java:502)
        at app//SgfParsingTest.singleNodeTree(SgfParsingTest.java:47)

SgfParsingTest > twoNodes() FAILED
    org.opentest4j.AssertionFailedError: 
    expected: SgfNode@420a85c4
     but was: SgfNode@4bf48f6
        at java.base@21.0.12.1/jdk.internal.reflect.DirectConstructorHandleAccessor.newInstance(DirectConstructorHandleAccessor.java:62)
        at java.base@21.0.12.1/java.lang.reflect.Constructor.newInstanceWithCaller(Constructor.java:502)
        at app//SgfParsingTest.twoNodes(SgfParsingTest.java:88)

SgfParsingTest > propertiesWithoutDelimiter() FAILED
    java.lang.AssertionError: [properties without delimiter] 
    Expecting code to raise a throwable.
        at SgfParsingTest.propertiesWithoutDelimiter(SgfParsingTest.java:63)

SgfParsingTest > treeWithNoNodes() FAILED
    java.lang.AssertionError: [tree with no nodes] 
    Expecting code to raise a throwable.
        at SgfParsingTest.treeWithNoNodes(SgfParsingTest.java:24)

13 tests completed, 9 failed

FAILURE: Build failed with an exception.

* What went wrong:
Execution failed for task ':test'.
> There were failing tests. See the report at: file://sgf-parsing/build/reports/tests/test/index.html

* Try:
> Run with --scan to get full insights.

Deprecated Gradle features were used in this build, making it incompatible with Gradle 9.0.

You can use '--warning-mode all' to show the individual deprecation warnings and determine if they come from your own scripts or plugins.

For more on this, please refer to https://docs.gradle.org/8.7/userguide/command_line_interface.html#sec:command_line_warnings in the Gradle documentation.

BUILD FAILED in 1s
3 actionable tasks: 3 executed

```