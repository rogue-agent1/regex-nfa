#!/usr/bin/env python3
"""regex_nfa - NFA-based regex engine built from Thompson's construction."""
import sys

class State:
    _id = 0
    def __init__(self):
        self.id = State._id; State._id += 1
        self.transitions = {}  # char -> [State]
        self.epsilon = []
        self.is_end = False

class NFA:
    def __init__(self, start, end):
        self.start = start; self.end = end
        self.end.is_end = True

def char_nfa(c):
    s, e = State(), State()
    s.transitions[c] = [e]
    return NFA(s, e)

def concat(a, b):
    a.end.is_end = False
    a.end.epsilon.append(b.start)
    return NFA(a.start, b.end)

def union(a, b):
    s, e = State(), State()
    s.epsilon.extend([a.start, b.start])
    a.end.is_end = False; b.end.is_end = False
    a.end.epsilon.append(e); b.end.epsilon.append(e)
    return NFA(s, e)

def star(a):
    s, e = State(), State()
    s.epsilon.extend([a.start, e])
    a.end.is_end = False
    a.end.epsilon.extend([a.start, e])
    return NFA(s, e)

def _epsilon_closure(states):
    stack = list(states)
    closure = set(states)
    while stack:
        s = stack.pop()
        for e in s.epsilon:
            if e not in closure:
                closure.add(e)
                stack.append(e)
    return closure

def matches(nfa, text):
    current = _epsilon_closure({nfa.start})
    for ch in text:
        nxt = set()
        for s in current:
            for t in s.transitions.get(ch, []):
                nxt.add(t)
        current = _epsilon_closure(nxt)
    return any(s.is_end for s in current)

def parse_regex(pattern):
    """Simple parser: supports concat, |, *, and ()"""
    pos = [0]
    def expr():
        t = term()
        while pos[0] < len(pattern) and pattern[pos[0]] == '|':
            pos[0] += 1
            t = union(t, term())
        return t
    def term():
        f = factor()
        while pos[0] < len(pattern) and pattern[pos[0]] not in ('|', ')'):
            f = concat(f, factor())
        return f
    def factor():
        b = base()
        while pos[0] < len(pattern) and pattern[pos[0]] == '*':
            pos[0] += 1
            b = star(b)
        return b
    def base():
        if pattern[pos[0]] == '(':
            pos[0] += 1
            e = expr()
            pos[0] += 1  # skip )
            return e
        c = pattern[pos[0]]
        pos[0] += 1
        return char_nfa(c)
    return expr()

def test():
    # ab
    nfa = parse_regex("ab")
    assert matches(nfa, "ab")
    assert not matches(nfa, "a")
    # a|b
    State._id = 0
    nfa2 = parse_regex("a|b")
    assert matches(nfa2, "a")
    assert matches(nfa2, "b")
    assert not matches(nfa2, "c")
    # a*
    State._id = 0
    nfa3 = parse_regex("a*")
    assert matches(nfa3, "")
    assert matches(nfa3, "aaa")
    assert not matches(nfa3, "b")
    # (a|b)*c
    State._id = 0
    nfa4 = parse_regex("(a|b)*c")
    assert matches(nfa4, "c")
    assert matches(nfa4, "abc")
    assert matches(nfa4, "aabbc")
    assert not matches(nfa4, "ab")
    print("regex_nfa: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: regex_nfa.py --test")
