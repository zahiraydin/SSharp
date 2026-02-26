# ⚔ S# — Sword Sharp

> *Forge your code. Wield your logic. March toward victory.*

S# (pronounced **Sword Sharp**) is a dynamically-typed, interpreted programming language with a medieval warrior aesthetic. Every keyword is a battle concept — you **forge** variables, define **blades** (functions), **strike** conditions, **march** through loops, and **wield** classes.

```
forge name = "Roland"
forge hp   = 100

blade greet(warrior) {
    shout gold("Hail, ") + bold(warrior) + gold("! Your quest begins.")
}

greet(name)

march i in range(3) {
    shout "⚔  Strike " + str(i + 1)
    sleep(0.4)
}

shout green("Victory!")
```

---

## ✨ Features

- **Expressive syntax** — readable keywords inspired by medieval combat
- **First-class functions** — blades are values, pass them around freely
- **Classes & inheritance** — `wield` your own types, `summon` instances
- **Built-in colors** — `red()`, `gold()`, `bold()` and more for terminal output
- **File I/O** — `read_file()`, `write_file()`, `append_file()`
- **Randomness** — `randint()`, `choice()`, `shuffle()` built right in
- **Error handling** — `try` / `catch` / `raise`
- **Multi-line strings** — triple-quote `"""..."""` support
- **Match/switch** — clean `duel` / `edge` syntax
- **Interactive REPL** — with a built-in `book` command for learning
- **Zero dependencies** — just Python 3.8+

---

## 🚀 Quick Start

**Requirements:** Python 3.8 or higher

```bash
# Clone the repo
git clone https://github.com/yourusername/ssharp.git
cd ssharp

# Start the interactive REPL
python3 ssharp_interpreter.py

# Run a .ssharp file
python3 ssharp_interpreter.py your_program.ssharp
```

Once in the REPL, type `book` to open the built-in learning guide.

---

## 📖 Language Overview

### Variables — `forge`
```
forge name   = "Aria"
forge level  = 15
forge alive  = true
forge weapon = nil
```

### Printing — `shout` / `whisper`
```
shout "Hello, warrior!"          ~ prints with newline
whisper "No newline here"        ~ prints without newline
shout red("Danger!") + gold(" Treasure found!")
```

### Conditions — `strike` / `parry` / `dodge`
```
strike hp >= 80 {
    shout "Healthy!"
} parry hp >= 40 {
    shout "Wounded."
} dodge {
    shout "Critical!"
}
```

### Loops — `charge` / `march`
```
~ While loop
forge i = 0
charge i < 5 {
    shout i
    i = i + 1
}

~ For-each loop
march item in ["Sword", "Shield", "Potion"] {
    shout item
}

~ Range loop
march i in range(10) {
    shout i
}
```

### Functions — `blade`
```
blade factorial(n) {
    strike n <= 1 { thrust 1 }
    thrust n * factorial(n - 1)
}

shout factorial(10)    ~ 3628800
```

### Classes — `wield` / `summon`
```
wield Dragon {
    blade init(self, name, hp) {
        self.name = name
        self.hp   = hp
    }

    blade roar(self) {
        shout red(self.name + " ROARS!")
    }
}

forge d = summon Dragon("Ignatharax", 500)
d.roar()
```

### Match/Switch — `duel` / `edge`
```
duel weapon {
    edge "sword"  { shout gold("A noble blade!") }
    edge "axe"    { shout red("A brutal axe!") }
    dodge         { shout "Unknown weapon." }
}
```

### Multi-line Strings
```
forge scroll = """
In the age of forgotten kings,
a language was forged in fire...
"""
shout scroll
```

### Colors
```
shout red("Error!")
shout green("Success!")
shout gold("Treasure!")
shout bold(cyan("S# is bussin"))
shout color("Custom", "magenta")
```
Available: `red` `green` `yellow` `blue` `cyan` `magenta` `orange` `pink` `gold` `bold` `dim` `underline`

### File I/O
```
write_file("save.txt", "HP: 100\nGold: 500")
forge data = read_file("save.txt")
shout file_exists("save.txt")    ~ true
append_file("log.txt", "Player logged in\n")
```

### Random
```
shout randint(1, 20)             ~ random int between 1 and 20
shout random()                   ~ random float 0.0–1.0
shout choice(["Fire", "Ice", "Lightning"])
shout shuffle([1, 2, 3, 4, 5])
```

### Error Handling
```
try {
    raise "The spell backfired!"
} catch err {
    shout "Caught: " + err
}
```

---

## 🔑 Keyword Reference

| S# Keyword | Meaning | Equivalent |
|---|---|---|
| `forge` | Declare variable | `var` / `let` |
| `blade` | Define function | `function` / `def` |
| `thrust` | Return a value | `return` |
| `shout` | Print (newline) | `print` |
| `whisper` | Print (no newline) | `print(..., end='')` |
| `strike` | If | `if` |
| `parry` | Else if | `elif` |
| `dodge` | Else | `else` |
| `charge` | While loop | `while` |
| `march` | For-each loop | `for...in` |
| `sheathe` | Break | `break` |
| `rest` | Continue | `continue` |
| `wield` | Define class | `class` |
| `summon` | Instantiate class | `new` |
| `inherit` | Extend class | `extends` |
| `self` | Instance reference | `this` |
| `duel` | Match/switch | `switch` |
| `edge` | Case | `case` |
| `try` | Try block | `try` |
| `catch` | Catch error | `catch` |
| `raise` | Throw error | `throw` |
| `true` / `false` | Booleans | `true` / `false` |
| `nil` | Null value | `null` / `None` |

---

## 🛠 Built-in Functions

### Types
`str()` `int()` `float()` `bool()` `type()`

### Math
`sqrt()` `abs()` `floor()` `ceil()` `round()` `max()` `min()`

### Strings
`upper()` `lower()` `len()` `split()` `join()` `contains()` `format()`

### Lists
`append()` `pop()` `len()` `contains()` `range()`

### Dicts
`keys()` `values()` `len()`

### Colors
`red()` `green()` `yellow()` `blue()` `cyan()` `magenta()` `orange()` `pink()` `gold()` `bold()` `dim()` `underline()` `color()`

### Files
`read_file()` `write_file()` `append_file()` `file_exists()`

### Random
`random()` `randint()` `choice()` `shuffle()`

### Time
`sleep()`

### I/O
`input()`

---

## 📚 The Built-in Book

S# ships with an interactive learning guide right inside the REPL. Just type:

```
book
```

It covers all 16 chapters — from variables to classes to the v2.0 features — with code examples you can copy and run immediately.

---

## 🗡 Example: RPG Battle

```
wield Fighter {
    blade init(self, name, hp, atk) {
        self.name = name
        self.hp   = hp
        self.atk  = atk
    }
    blade attack(self, foe) {
        foe.hp = foe.hp - self.atk
        shout format("{} hits {} for {} dmg → {} HP",
            self.name, foe.name, str(self.atk), str(foe.hp))
        strike foe.hp <= 0 {
            shout red("  ☠  " + foe.name + " has fallen!")
        }
    }
    blade alive(self) { thrust self.hp > 0 }
}

forge hero  = summon Fighter("Sir Aldric", 80, 22)
forge enemy = summon Fighter("Shadow Drake", 100, 18)

shout gold("═" * 35)
shout gold("       ⚔  BATTLE BEGIN  ⚔")
shout gold("═" * 35)

forge round = 1
charge hero.alive() and enemy.alive() {
    shout cyan("— Round " + str(round) + " —")
    hero.attack(enemy)
    strike enemy.alive() { enemy.attack(hero) }
    round = round + 1
}

strike hero.alive() {
    shout bold(green("Victory! " + hero.name + " wins!"))
} dodge {
    shout bold(red(enemy.name + " wins!"))
}
```

---

## 📁 Project Structure

```
ssharp/
├── ssharp_interpreter.py   # The full S# interpreter
├── examples/
│   ├── hello.ssharp        # Hello world
│   ├── battle.ssharp       # RPG battle demo
│   └── ...
├── README.md
└── logo.svg
```

---

## 🤝 Contributing

S# is open source and welcomes contributions! Ideas for what to add:

- New built-in functions
- Better error messages
- VS Code syntax highlighting extension
- More example programs
- Performance improvements

Open an issue or pull request — all skill levels welcome.

---

## 📜 License

MIT License — free to use, modify, and distribute.

---

<p align="center">
  <em>⚔ Forged with fire. Wielded with purpose. ⚔</em>
</p>
