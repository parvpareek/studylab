---
id: CAFE
track: PY
track name: Python
title: A café bill that splits itself
subtitle: Make a program you can use the next time you eat out with friends
role: workshop
skills: make.cafe-bill
why: From the course
order: 13.5
---

Four of you had coffee. The bill comes, and it has to be split. Somebody takes out a phone, types all the prices, forgets one, and starts again.

You can write the program that ends this. Here it is, after you finish:

```output
Blue Cup
Hello Asha!
Items: 4
Total: 600
10% off: 60
To pay: 540
Each pays: 135
Left over: 0
```

It knows who is asking. It adds the thing somebody ordered late. It takes 10% off a big bill by itself, and it splits what's left.

?? Which parts of this could you already write today?

All of them. There is nothing new in this workshop: you've used `input()`, lists, sums and `if` before. What's new is putting them together in one program.

You'll make it in 10 small steps, and it runs after every one. At the start, I tell you exactly what to add. Later I only say what the café wants. The last steps are all yours.

## Exercises

### The name over the door

Every bill starts with the name of the café. Print `Blue Cup`.

```start
# the café's name goes here
```

```solution
print("Blue Cup")
```

```output
Blue Cup
```

Skills: fnd.print
Hint: Use `print( )`, with the name in quotes.
Hint: `print("Blue Cup")`
Id: CAFE-s1

### Say hello

Now it should know who is there. Under your line, ask for a name with `input()` and keep it in `name`. Then print a hello with that name in it.

```solution
print("Blue Cup")
name = input("Your name? ")
print(f"Hello {name}!")
```

```input
Asha
```

```output
Blue Cup
Hello Asha!
```

```input
Leo
```

```output
Blue Cup
Hello Leo!
```

Skills: py.input, py.f-strings
Hint: `name = input("Your name? ")` asks and keeps the answer.
Hint: Put an `f` before the quotes, and `{name}` where the name goes.
Id: CAFE-s2

### What did they order?

Three things are on the table: 120, 80 and 150. Put these prices in a list called `prices`. Then print how many things there are, and let `len()` do the counting.

```solution
print("Blue Cup")
name = input("Your name? ")
print(f"Hello {name}!")
prices = [120, 80, 150]
print(f"Items: {len(prices)}")
```

```input
Asha
```

```output
Blue Cup
Hello Asha!
Items: 3
```

Set: prices = [60, 90]

```input
Leo
```

```output
Blue Cup
Hello Leo!
Items: 2
```

Skills: py.lists, py.f-strings
Hint: A list has square brackets, with commas between the items.
Hint: `len(prices)` is the number of things in the list. It can go inside `{ }`.
Id: CAFE-s3

### One more coffee, please

Somebody always orders one more thing at the end. After the line with your list, ask what it costs, and add that price to the list. The number of items must count it too.

```solution
print("Blue Cup")
name = input("Your name? ")
print(f"Hello {name}!")
prices = [120, 80, 150]
extra = int(input("One more thing. What does it cost? "))
prices.append(extra)
print(f"Items: {len(prices)}")
```

```input
Asha
100
```

```output
Blue Cup
Hello Asha!
Items: 4
```

Set: prices = [60, 90]

```input
Leo
40
```

```output
Blue Cup
Hello Leo!
Items: 3
```

Skills: py.lists, py.numbers-types
Hint: What does `input()` give you, text or a number? You need a number in the list.
Hint: `prices.append(…)` puts one more at the end. Do it before you count.
Id: CAFE-s4

### What does it cost?

The part everyone waits for. Show the total of all the prices.

```solution
print("Blue Cup")
name = input("Your name? ")
print(f"Hello {name}!")
prices = [120, 80, 150]
extra = int(input("One more thing. What does it cost? "))
prices.append(extra)
print(f"Items: {len(prices)}")
total = sum(prices)
print(f"Total: {total}")
```

```input
Asha
100
```

```output
Blue Cup
Hello Asha!
Items: 4
Total: 450
```

Set: prices = [60, 90]

```input
Leo
40
```

```output
Blue Cup
Hello Leo!
Items: 3
Total: 190
```

Skills: py.lists, py.f-strings
Hint: `sum(prices)` adds up a whole list. Keep the answer in `total`; you'll need it again.
Id: CAFE-s5

### Big orders get 10% off

The café takes 10% off when the total is 500 or more. Then the bill shows how much came off. At the end it always shows what there is to pay. Work with whole numbers: `//` gives you one tenth without a decimal point.

```solution
print("Blue Cup")
name = input("Your name? ")
print(f"Hello {name}!")
prices = [120, 80, 150]
extra = int(input("One more thing. What does it cost? "))
prices.append(extra)
print(f"Items: {len(prices)}")
total = sum(prices)
print(f"Total: {total}")
if total >= 500:
    off = total // 10
    print(f"10% off: {off}")
    total = total - off
print(f"To pay: {total}")
```

```input
Asha
100
```

```output
Blue Cup
Hello Asha!
Items: 4
Total: 450
To pay: 450
```

```input
Asha
250
```

```output
Blue Cup
Hello Asha!
Items: 4
Total: 600
10% off: 60
To pay: 540
```

Set: prices = [150, 200]

```input
Leo
150
```

```output
Blue Cup
Hello Leo!
Items: 3
Total: 500
10% off: 50
To pay: 450
```

Skills: py.if, py.sums
Hint: Only two things happen inside the `if`: show what came off, and make `total` smaller. The last line is for everybody.
Id: CAFE-s6

### Split it

Now what you came for. Ask how many people are paying. Show what each one pays, in whole numbers, and how much is left over.

```solution
print("Blue Cup")
name = input("Your name? ")
print(f"Hello {name}!")
prices = [120, 80, 150]
extra = int(input("One more thing. What does it cost? "))
prices.append(extra)
print(f"Items: {len(prices)}")
total = sum(prices)
print(f"Total: {total}")
if total >= 500:
    off = total // 10
    print(f"10% off: {off}")
    total = total - off
print(f"To pay: {total}")
people = int(input("How many people? "))
each = total // people
left = total % people
print(f"Each pays: {each}")
print(f"Left over: {left}")
```

```input
Asha
100
4
```

```output
Blue Cup
Hello Asha!
Items: 4
Total: 450
To pay: 450
Each pays: 112
Left over: 2
```

```input
Asha
250
7
```

```output
Blue Cup
Hello Asha!
Items: 4
Total: 600
10% off: 60
To pay: 540
Each pays: 77
Left over: 1
```

Skills: py.sums, py.numbers-types
Hint: You know a sign for sharing in whole numbers, and another one for what's left.
Id: CAFE-s7

### Free cake

The café's owner has an idea: a table with 6 people or more, that has 1000 or more to pay, gets a free cake. The bill should tell them.

```solution
print("Blue Cup")
name = input("Your name? ")
print(f"Hello {name}!")
prices = [120, 80, 150]
extra = int(input("One more thing. What does it cost? "))
prices.append(extra)
print(f"Items: {len(prices)}")
total = sum(prices)
print(f"Total: {total}")
if total >= 500:
    off = total // 10
    print(f"10% off: {off}")
    total = total - off
print(f"To pay: {total}")
people = int(input("How many people? "))
each = total // people
left = total % people
print(f"Each pays: {each}")
print(f"Left over: {left}")
if people >= 6 and total >= 1000:
    print("Free cake for the table!")
```

```input
Asha
900
6
```

```output
Blue Cup
Hello Asha!
Items: 4
Total: 1250
10% off: 125
To pay: 1125
Each pays: 187
Left over: 3
Free cake for the table!
```

```input
Asha
900
5
```

```output
Blue Cup
Hello Asha!
Items: 4
Total: 1250
10% off: 125
To pay: 1125
Each pays: 225
Left over: 0
```

```input
Asha
100
6
```

```output
Blue Cup
Hello Asha!
Items: 4
Total: 450
To pay: 450
Each pays: 75
Left over: 0
```

Skills: py.booleans, py.if
Alone: yes
Id: CAFE-s8

### Somebody types 0

Run your program and say that 0 people are paying. It stops with an error, in front of the guests. Make it say `Nobody to split with` instead, and nothing after that. For everyone else, it works as before.

```solution
print("Blue Cup")
name = input("Your name? ")
print(f"Hello {name}!")
prices = [120, 80, 150]
extra = int(input("One more thing. What does it cost? "))
prices.append(extra)
print(f"Items: {len(prices)}")
total = sum(prices)
print(f"Total: {total}")
if total >= 500:
    off = total // 10
    print(f"10% off: {off}")
    total = total - off
print(f"To pay: {total}")
people = int(input("How many people? "))
if people == 0:
    print("Nobody to split with")
else:
    each = total // people
    left = total % people
    print(f"Each pays: {each}")
    print(f"Left over: {left}")
    if people >= 6 and total >= 1000:
        print("Free cake for the table!")
```

```input
Asha
100
0
```

```output
Blue Cup
Hello Asha!
Items: 4
Total: 450
To pay: 450
Nobody to split with
```

```input
Asha
900
6
```

```output
Blue Cup
Hello Asha!
Items: 4
Total: 1250
10% off: 125
To pay: 1125
Each pays: 187
Left over: 3
Free cake for the table!
```

```input
Leo
30
2
```

```output
Blue Cup
Hello Leo!
Items: 4
Total: 380
To pay: 380
Each pays: 190
Left over: 0
```

Skills: py.if, py.sums, py.numbers-types
Alone: yes
Id: CAFE-s9

### Make it yours

It's your program now. Change anything you like: your own café, your own prices, a tip, a joke at the bottom. If it runs, it counts.

No idea? What would *you* want to see on a bill?

```input
Asha
100
4
```

Kind: own
Id: CAFE-s10
