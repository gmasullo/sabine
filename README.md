# Sabine

A parser generator (framework?) written in Python.

Writing a parser is almost always a complex task.

There are many ways to do it: recursive descent parsers, LALR(1), and others.  
Almost always, parser generators require a side program/library/utility (called a **scanner**) that helps split the input into **tokens**.

Some parsing techniques are more suitable for handwritten implementations (this is often the case with recursive descent parsers), while others are better generated automatically by parser generators.

---

## What is Sabine?

Sabine is a tool to generate parsers — or at least, that’s the goal 🙂

It includes:

- a scanner (tokenizer generator)
- a parser generator

These can be used together to build a complete parsing pipeline.

---

## Roadmap

Before diving into the documentation, here is the plan:

- Grammar and PDA classes  
- DFA and NFA classes  
- Loaders and Generators  

---

## Disclaimer

This document (and everything else in this repository) may be:

- inaccurate  
- incomplete  
- confusing  
- far from academic standards  

---

## Installation

### 1. Create a virtual environment

```bash
python3 -m venv myenv
```

### 2. Activate it

```bash
. ./myenv/bin/activate
```

### 3. Install Sabine

```bash
pip install git+ssh://git@github.com/gmasullo/sabine.git
```

---

## PDAs and Grammars

A **Push Down Automaton (PDA)** is an abstract machine that processes a sequence of symbols (inputs). At the end of the sequence, it decides whether to **accept** or **reject** it.

The set of all accepted sequences is called a **language**.

Usually, PDAs are used in reverse:  
given a set of valid sequences, we try to build a PDA that accepts them and rejects all others.

There are also other classes of abstract machines that recognize languages. They differ in:

- architecture  
- expressive power

---

## Creating a Grammar in Sabine

```python
from sabine.Grammar import Grammar

grammar = Grammar("test", [
  ["input", ["number", "plus", "number"]]
])

grammar.describe()
```

---

## TL;DR

Sabine is:

- a grammar + PDA-based parser generator  
- includes both scanner and parser  
- lets you define grammars and inspect automata  
