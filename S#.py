#!/usr/bin/env python3
"""
S# (Sword Sharp) Interpreter
A medieval-themed programming language where code is forged like a blade.
"""

import sys
import re
import math
import os
import random
import time

# ─────────────────────────────────────────────
#  TOKENS
# ─────────────────────────────────────────────
TT_INT        = 'INT'
TT_FLOAT      = 'FLOAT'
TT_STRING     = 'STRING'
TT_BOOL       = 'BOOL'
TT_IDENT      = 'IDENT'
TT_KEYWORD    = 'KEYWORD'
TT_PLUS       = 'PLUS'
TT_MINUS      = 'MINUS'
TT_MUL        = 'MUL'
TT_DIV        = 'DIV'
TT_MOD        = 'MOD'
TT_POW        = 'POW'
TT_EQ         = 'EQ'
TT_EQEQ       = 'EQEQ'
TT_NEQ        = 'NEQ'
TT_LT         = 'LT'
TT_GT         = 'GT'
TT_LTE        = 'LTE'
TT_GTE        = 'GTE'
TT_LPAREN     = 'LPAREN'
TT_RPAREN     = 'RPAREN'
TT_LBRACE     = 'LBRACE'
TT_RBRACE     = 'RBRACE'
TT_LBRACKET   = 'LBRACKET'
TT_RBRACKET   = 'RBRACKET'
TT_COMMA      = 'COMMA'
TT_DOT        = 'DOT'
TT_COLON      = 'COLON'
TT_NEWLINE    = 'NEWLINE'
TT_EOF        = 'EOF'
TT_ARROW      = 'ARROW'

KEYWORDS = {
    'forge',       # variable declaration
    'blade',       # function declaration
    'shout',       # print
    'whisper',     # print without newline
    'strike',      # if
    'parry',       # else if
    'dodge',       # else
    'charge',      # while loop
    'march',       # for loop
    'in',          # for ... in
    'thrust',      # return
    'sheathe',     # break
    'rest',        # continue
    'true',
    'false',
    'nil',
    'and',
    'or',
    'not',
    'quest',       # import
    'armory',      # list literal keyword (optional)
    'vault',       # dict literal keyword (optional)
    'wield',       # class
    'inherit',     # extends
    'self',
    'summon',      # new / constructor call
    'try',
    'catch',
    'raise',
    'pass',
    'duel',        # match/switch
    'edge',        # case
}

# ─────────────────────────────────────────────
#  LEXER
# ─────────────────────────────────────────────
class Token:
    def __init__(self, type_, value=None, line=0):
        self.type  = type_
        self.value = value
        self.line  = line

    def __repr__(self):
        return f'Token({self.type}, {self.value!r})'

class LexerError(Exception):
    def __init__(self, msg, line):
        super().__init__(f"\n  ⚔  [Line {line}] The royal scribes could not read '{msg}'.\n      Rewrite thy orders so the army may march!\n")

class ParseError(Exception):
    def __init__(self, msg, line):
        super().__init__(f"\n  ⚔  [Line {line}] The scouts returned baffled — {msg}.\n      Rewrite thy orders so the army may march!\n")

class Lexer:
    def __init__(self, source):
        self.src   = source
        self.pos   = 0
        self.line  = 1
        self.tokens = []

    def peek(self, offset=0):
        p = self.pos + offset
        return self.src[p] if p < len(self.src) else '\0'

    def advance(self):
        ch = self.src[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line += 1
        return ch

    def tokenize(self):
        while self.pos < len(self.src):
            self.skip_whitespace_and_comments()
            if self.pos >= len(self.src):
                break
            ch = self.peek()

            if ch == '\n':
                self.tokens.append(Token(TT_NEWLINE, '\n', self.line))
                self.advance()
            elif ch.isdigit() or (ch == '.' and self.peek(1).isdigit()):
                self.read_number()
            elif ch == '"' and self.peek(1) == '"' and self.peek(2) == '"':
                self.read_multiline_string()
            elif ch == '"' or ch == "'":
                self.read_string(ch)
            elif ch.isalpha() or ch == '_':
                self.read_ident()
            elif ch == '+':
                self.advance(); self.tokens.append(Token(TT_PLUS, '+', self.line))
            elif ch == '-':
                self.advance()
                if self.peek() == '>':
                    self.advance(); self.tokens.append(Token(TT_ARROW, '->', self.line))
                else:
                    self.tokens.append(Token(TT_MINUS, '-', self.line))
            elif ch == '*':
                self.advance()
                if self.peek() == '*':
                    self.advance(); self.tokens.append(Token(TT_POW, '**', self.line))
                else:
                    self.tokens.append(Token(TT_MUL, '*', self.line))
            elif ch == '/':
                self.advance(); self.tokens.append(Token(TT_DIV, '/', self.line))
            elif ch == '%':
                self.advance(); self.tokens.append(Token(TT_MOD, '%', self.line))
            elif ch == '=':
                self.advance()
                if self.peek() == '=':
                    self.advance(); self.tokens.append(Token(TT_EQEQ, '==', self.line))
                else:
                    self.tokens.append(Token(TT_EQ, '=', self.line))
            elif ch == '!':
                self.advance()
                if self.peek() == '=':
                    self.advance(); self.tokens.append(Token(TT_NEQ, '!=', self.line))
                else:
                    raise LexerError(f"the symbol '!' needs a companion '=' to mean 'not equal'", self.line)
            elif ch == '<':
                self.advance()
                if self.peek() == '=':
                    self.advance(); self.tokens.append(Token(TT_LTE, '<=', self.line))
                else:
                    self.tokens.append(Token(TT_LT, '<', self.line))
            elif ch == '>':
                self.advance()
                if self.peek() == '=':
                    self.advance(); self.tokens.append(Token(TT_GTE, '>=', self.line))
                else:
                    self.tokens.append(Token(TT_GT, '>', self.line))
            elif ch == '(':
                self.advance(); self.tokens.append(Token(TT_LPAREN, '(', self.line))
            elif ch == ')':
                self.advance(); self.tokens.append(Token(TT_RPAREN, ')', self.line))
            elif ch == '{':
                self.advance(); self.tokens.append(Token(TT_LBRACE, '{', self.line))
            elif ch == '}':
                self.advance(); self.tokens.append(Token(TT_RBRACE, '}', self.line))
            elif ch == '[':
                self.advance(); self.tokens.append(Token(TT_LBRACKET, '[', self.line))
            elif ch == ']':
                self.advance(); self.tokens.append(Token(TT_RBRACKET, ']', self.line))
            elif ch == ',':
                self.advance(); self.tokens.append(Token(TT_COMMA, ',', self.line))
            elif ch == '.':
                self.advance(); self.tokens.append(Token(TT_DOT, '.', self.line))
            elif ch == ':':
                self.advance(); self.tokens.append(Token(TT_COLON, ':', self.line))
            else:
                raise LexerError(f"the character {ch!r}", self.line)

        self.tokens.append(Token(TT_EOF, None, self.line))
        return self.tokens

    def skip_whitespace_and_comments(self):
        while self.pos < len(self.src):
            ch = self.peek()
            if ch in (' ', '\t', '\r'):
                self.advance()
            elif ch == '~':  # single-line comment
                while self.pos < len(self.src) and self.peek() != '\n':
                    self.advance()
            elif ch == '#' and self.peek(1) == '~':  # block comment  #~ ... ~#
                self.advance(); self.advance()
                while self.pos < len(self.src):
                    if self.peek() == '~' and self.peek(1) == '#':
                        self.advance(); self.advance(); break
                    self.advance()
            else:
                break

    def read_number(self):
        start = self.pos
        is_float = False
        while self.pos < len(self.src) and (self.peek().isdigit() or self.peek() == '.'):
            if self.peek() == '.':
                if is_float:
                    break
                is_float = True
            self.advance()
        raw = self.src[start:self.pos]
        if is_float:
            self.tokens.append(Token(TT_FLOAT, float(raw), self.line))
        else:
            self.tokens.append(Token(TT_INT, int(raw), self.line))

    def read_multiline_string(self):
        # skip opening """
        self.advance(); self.advance(); self.advance()
        result = []
        while self.pos < len(self.src):
            if self.peek() == '"' and self.peek(1) == '"' and self.peek(2) == '"':
                self.advance(); self.advance(); self.advance()
                break
            result.append(self.advance())
        self.tokens.append(Token(TT_STRING, ''.join(result), self.line))

    def read_string(self, quote):
        self.advance()  # skip opening quote
        result = []
        while self.pos < len(self.src) and self.peek() != quote:
            ch = self.advance()
            if ch == '\\':
                esc = self.advance()
                result.append({'n': '\n', 't': '\t', '\\': '\\', '"': '"', "'": "'"}.get(esc, esc))
            else:
                result.append(ch)
        self.advance()  # skip closing quote
        self.tokens.append(Token(TT_STRING, ''.join(result), self.line))

    def read_ident(self):
        start = self.pos
        while self.pos < len(self.src) and (self.peek().isalnum() or self.peek() == '_'):
            self.advance()
        name = self.src[start:self.pos]
        if name in ('true', 'false'):
            self.tokens.append(Token(TT_BOOL, name == 'true', self.line))
        elif name == 'nil':
            self.tokens.append(Token(TT_KEYWORD, 'nil', self.line))
        elif name in KEYWORDS:
            self.tokens.append(Token(TT_KEYWORD, name, self.line))
        else:
            self.tokens.append(Token(TT_IDENT, name, self.line))

# ─────────────────────────────────────────────
#  AST NODES
# ─────────────────────────────────────────────
class Node: pass

class NumberNode(Node):
    def __init__(self, value): self.value = value
class StringNode(Node):
    def __init__(self, value): self.value = value
class BoolNode(Node):
    def __init__(self, value): self.value = value
class NilNode(Node): pass
class IdentNode(Node):
    def __init__(self, name): self.name = name
class BinOpNode(Node):
    def __init__(self, left, op, right): self.left=left; self.op=op; self.right=right
class UnaryOpNode(Node):
    def __init__(self, op, node): self.op=op; self.node=node
class AssignNode(Node):
    def __init__(self, name, value, declare=False): self.name=name; self.value=value; self.declare=declare
class ForgeNode(Node):
    def __init__(self, name, value): self.name=name; self.value=value
class BlockNode(Node):
    def __init__(self, stmts): self.stmts=stmts
class ShoutNode(Node):
    def __init__(self, expr, newline=True): self.expr=expr; self.newline=newline
class StrikeNode(Node):
    def __init__(self, cond, then, parries=None, dodge=None):
        self.cond=cond; self.then=then; self.parries=parries or []; self.dodge=dodge
class ChargeNode(Node):
    def __init__(self, cond, body): self.cond=cond; self.body=body
class MarchNode(Node):
    def __init__(self, var, iterable, body): self.var=var; self.iterable=iterable; self.body=body
class BladeNode(Node):
    def __init__(self, name, params, body): self.name=name; self.params=params; self.body=body
class CallNode(Node):
    def __init__(self, callee, args): self.callee=callee; self.args=args
class ThrustNode(Node):
    def __init__(self, value): self.value=value
class SheatheNode(Node): pass
class RestNode(Node): pass
class ListNode(Node):
    def __init__(self, elements): self.elements=elements
class DictNode(Node):
    def __init__(self, pairs): self.pairs=pairs  # [(key_expr, val_expr)]
class IndexNode(Node):
    def __init__(self, obj, index): self.obj=obj; self.index=index
class IndexAssignNode(Node):
    def __init__(self, obj, index, value): self.obj=obj; self.index=index; self.value=value
class DotNode(Node):
    def __init__(self, obj, attr): self.obj=obj; self.attr=attr
class DotAssignNode(Node):
    def __init__(self, obj, attr, value): self.obj=obj; self.attr=attr; self.value=value
class WieldNode(Node):
    def __init__(self, name, parent, body): self.name=name; self.parent=parent; self.body=body
class SummonNode(Node):
    def __init__(self, class_name, args): self.class_name=class_name; self.args=args
class TryNode(Node):
    def __init__(self, try_block, catch_var, catch_block): 
        self.try_block=try_block; self.catch_var=catch_var; self.catch_block=catch_block
class RaiseNode(Node):
    def __init__(self, expr): self.expr=expr
class PassNode(Node): pass
class DuelNode(Node):
    # duel expr { edge val1 { } edge val2 { } dodge { } }
    def __init__(self, expr, cases, default):
        self.expr=expr; self.cases=cases; self.default=default  # cases = [(val_expr, body)]

# ─────────────────────────────────────────────
#  PARSER
# ─────────────────────────────────────────────
class ParseError(Exception):
    def __init__(self, msg, line):
        super().__init__(f"\n  ⚔  [Line {line}] The scouts returned baffled — {msg}.\n      Rewrite thy orders so the army may march!\n")

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self, offset=0):
        p = self.pos + offset
        return self.tokens[p] if p < len(self.tokens) else self.tokens[-1]

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def eat(self, type_, value=None):
        tok = self.peek()
        if tok.type != type_:
            raise ParseError(f"expected {type_} but the scroll says {tok.type} ({tok.value!r})", tok.line)
        if value is not None and tok.value != value:
            raise ParseError(f"expected '{value}' but found '{tok.value}'", tok.line)
        return self.advance()

    def skip_newlines(self):
        while self.peek().type == TT_NEWLINE:
            self.advance()

    def parse(self):
        stmts = []
        self.skip_newlines()
        while self.peek().type != TT_EOF:
            stmts.append(self.parse_statement())
            while self.peek().type == TT_NEWLINE:
                self.advance()
        return BlockNode(stmts)

    def parse_block(self):
        self.eat(TT_LBRACE)
        self.skip_newlines()
        stmts = []
        while self.peek().type not in (TT_RBRACE, TT_EOF):
            stmts.append(self.parse_statement())
            while self.peek().type == TT_NEWLINE:
                self.advance()
        self.eat(TT_RBRACE)
        return BlockNode(stmts)

    def parse_statement(self):
        tok = self.peek()

        if tok.type == TT_KEYWORD:
            if tok.value == 'forge':
                return self.parse_forge()
            elif tok.value == 'shout':
                return self.parse_shout()
            elif tok.value == 'whisper':
                return self.parse_whisper()
            elif tok.value == 'strike':
                return self.parse_strike()
            elif tok.value == 'charge':
                return self.parse_charge()
            elif tok.value == 'march':
                return self.parse_march()
            elif tok.value == 'blade':
                return self.parse_blade()
            elif tok.value == 'thrust':
                self.advance()
                val = self.parse_expr() if self.peek().type != TT_NEWLINE else NilNode()
                return ThrustNode(val)
            elif tok.value == 'sheathe':
                self.advance(); return SheatheNode()
            elif tok.value == 'rest':
                self.advance(); return RestNode()
            elif tok.value == 'wield':
                return self.parse_wield()
            elif tok.value == 'try':
                return self.parse_try()
            elif tok.value == 'raise':
                self.advance()
                return RaiseNode(self.parse_expr())
            elif tok.value == 'pass':
                self.advance(); return PassNode()
            elif tok.value == 'duel':
                return self.parse_duel()

        # expression statement (assignment or call)
        expr = self.parse_expr()

        # assignment check
        if self.peek().type == TT_EQ:
            self.advance()
            value = self.parse_expr()
            if isinstance(expr, IdentNode):
                return AssignNode(expr.name, value)
            elif isinstance(expr, IndexNode):
                return IndexAssignNode(expr.obj, expr.index, value)
            elif isinstance(expr, DotNode):
                return DotAssignNode(expr.obj, expr.attr, value)
            else:
                raise ParseError("you can only assign to a variable, list index, or object field — not to a raw expression", tok.line)
        return expr

    def parse_forge(self):
        self.eat(TT_KEYWORD, 'forge')
        name = self.eat(TT_IDENT).value
        self.eat(TT_EQ)
        value = self.parse_expr()
        return ForgeNode(name, value)

    def parse_shout(self):
        self.eat(TT_KEYWORD, 'shout')
        expr = self.parse_expr()
        return ShoutNode(expr, newline=True)

    def parse_whisper(self):
        self.eat(TT_KEYWORD, 'whisper')
        expr = self.parse_expr()
        return ShoutNode(expr, newline=False)

    def parse_strike(self):
        self.eat(TT_KEYWORD, 'strike')
        cond = self.parse_expr()
        then = self.parse_block()
        parries = []
        dodge = None
        while self.peek().type == TT_KEYWORD and self.peek().value == 'parry':
            self.advance()
            pcond = self.parse_expr()
            pbody = self.parse_block()
            parries.append((pcond, pbody))
        if self.peek().type == TT_KEYWORD and self.peek().value == 'dodge':
            self.advance()
            dodge = self.parse_block()
        return StrikeNode(cond, then, parries, dodge)

    def parse_charge(self):
        self.eat(TT_KEYWORD, 'charge')
        cond = self.parse_expr()
        body = self.parse_block()
        return ChargeNode(cond, body)

    def parse_march(self):
        self.eat(TT_KEYWORD, 'march')
        var = self.eat(TT_IDENT).value
        self.eat(TT_KEYWORD, 'in')
        iterable = self.parse_expr()
        body = self.parse_block()
        return MarchNode(var, iterable, body)

    def parse_blade(self):
        self.eat(TT_KEYWORD, 'blade')
        name = self.eat(TT_IDENT).value
        self.eat(TT_LPAREN)
        params = []
        def eat_param():
            tok = self.peek()
            if tok.type == TT_KEYWORD and tok.value == 'self':
                self.advance(); return 'self'
            return self.eat(TT_IDENT).value
        if self.peek().type != TT_RPAREN:
            params.append(eat_param())
            while self.peek().type == TT_COMMA:
                self.advance()
                params.append(eat_param())
        self.eat(TT_RPAREN)
        body = self.parse_block()
        return BladeNode(name, params, body)

    def parse_duel(self):
        self.eat(TT_KEYWORD, 'duel')
        expr = self.parse_expr()
        self.eat(TT_LBRACE)
        self.skip_newlines()
        cases = []
        default = None
        while self.peek().type not in (TT_RBRACE, TT_EOF):
            if self.peek().type == TT_KEYWORD and self.peek().value == 'edge':
                self.advance()
                val = self.parse_expr()
                body = self.parse_block()
                cases.append((val, body))
            elif self.peek().type == TT_KEYWORD and self.peek().value == 'dodge':
                self.advance()
                default = self.parse_block()
            self.skip_newlines()
        self.eat(TT_RBRACE)
        return DuelNode(expr, cases, default)

    def parse_wield(self):
        self.eat(TT_KEYWORD, 'wield')
        name = self.eat(TT_IDENT).value
        parent = None
        if self.peek().type == TT_KEYWORD and self.peek().value == 'inherit':
            self.advance()
            parent = self.eat(TT_IDENT).value
        body = self.parse_block()
        return WieldNode(name, parent, body)

    def parse_try(self):
        self.eat(TT_KEYWORD, 'try')
        try_block = self.parse_block()
        self.eat(TT_KEYWORD, 'catch')
        catch_var = self.eat(TT_IDENT).value
        catch_block = self.parse_block()
        return TryNode(try_block, catch_var, catch_block)

    # ── expression parsing (Pratt-like) ──
    def parse_expr(self):
        return self.parse_or()

    def parse_or(self):
        left = self.parse_and()
        while self.peek().type == TT_KEYWORD and self.peek().value == 'or':
            op = self.advance().value
            left = BinOpNode(left, op, self.parse_and())
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.peek().type == TT_KEYWORD and self.peek().value == 'and':
            op = self.advance().value
            left = BinOpNode(left, op, self.parse_not())
        return left

    def parse_not(self):
        if self.peek().type == TT_KEYWORD and self.peek().value == 'not':
            op = self.advance().value
            return UnaryOpNode(op, self.parse_not())
        return self.parse_compare()

    def parse_compare(self):
        left = self.parse_add()
        while self.peek().type in (TT_EQEQ, TT_NEQ, TT_LT, TT_GT, TT_LTE, TT_GTE):
            op = self.advance().value
            left = BinOpNode(left, op, self.parse_add())
        return left

    def parse_add(self):
        left = self.parse_mul()
        while self.peek().type in (TT_PLUS, TT_MINUS):
            op = self.advance().value
            left = BinOpNode(left, op, self.parse_mul())
        return left

    def parse_mul(self):
        left = self.parse_pow()
        while self.peek().type in (TT_MUL, TT_DIV, TT_MOD):
            op = self.advance().value
            left = BinOpNode(left, op, self.parse_pow())
        return left

    def parse_pow(self):
        left = self.parse_unary()
        if self.peek().type == TT_POW:
            op = self.advance().value
            right = self.parse_pow()  # right associative
            return BinOpNode(left, op, right)
        return left

    def parse_unary(self):
        if self.peek().type == TT_MINUS:
            op = self.advance().value
            return UnaryOpNode(op, self.parse_unary())
        return self.parse_postfix()

    def parse_postfix(self):
        node = self.parse_primary()
        while True:
            if self.peek().type == TT_LPAREN:
                self.advance()
                args = []
                self.skip_newlines()
                if self.peek().type != TT_RPAREN:
                    args.append(self.parse_expr())
                    while self.peek().type == TT_COMMA:
                        self.advance()
                        self.skip_newlines()
                        if self.peek().type == TT_RPAREN:
                            break
                        args.append(self.parse_expr())
                self.skip_newlines()
                self.eat(TT_RPAREN)
                node = CallNode(node, args)
            elif self.peek().type == TT_LBRACKET:
                self.advance()
                idx = self.parse_expr()
                self.eat(TT_RBRACKET)
                node = IndexNode(node, idx)
            elif self.peek().type == TT_DOT:
                self.advance()
                attr = self.eat(TT_IDENT).value
                node = DotNode(node, attr)
            else:
                break
        return node

    def parse_primary(self):
        tok = self.peek()
        if tok.type == TT_INT:
            self.advance(); return NumberNode(tok.value)
        elif tok.type == TT_FLOAT:
            self.advance(); return NumberNode(tok.value)
        elif tok.type == TT_STRING:
            self.advance(); return StringNode(tok.value)
        elif tok.type == TT_BOOL:
            self.advance(); return BoolNode(tok.value)
        elif tok.type == TT_KEYWORD and tok.value == 'nil':
            self.advance(); return NilNode()
        elif tok.type == TT_KEYWORD and tok.value == 'self':
            self.advance(); return IdentNode('self')
        elif tok.type == TT_KEYWORD and tok.value == 'summon':
            self.advance()
            class_name = self.eat(TT_IDENT).value
            self.eat(TT_LPAREN)
            args = []
            if self.peek().type != TT_RPAREN:
                args.append(self.parse_expr())
                while self.peek().type == TT_COMMA:
                    self.advance(); args.append(self.parse_expr())
            self.eat(TT_RPAREN)
            return SummonNode(class_name, args)
        elif tok.type == TT_IDENT:
            self.advance(); return IdentNode(tok.value)
        elif tok.type == TT_LPAREN:
            self.advance()
            expr = self.parse_expr()
            self.eat(TT_RPAREN)
            return expr
        elif tok.type == TT_LBRACKET:
            return self.parse_list()
        elif tok.type == TT_LBRACE:
            return self.parse_dict()
        elif tok.type == TT_KEYWORD and tok.value == 'blade':
            # anonymous blade (lambda-like)
            return self.parse_blade_expr()
        else:
            raise ParseError(f"the word '{tok.value}' appeared where the army expected a value or expression", tok.line)

    def parse_blade_expr(self):
        self.eat(TT_KEYWORD, 'blade')
        self.eat(TT_LPAREN)
        params = []
        if self.peek().type != TT_RPAREN:
            params.append(self.eat(TT_IDENT).value)
            while self.peek().type == TT_COMMA:
                self.advance(); params.append(self.eat(TT_IDENT).value)
        self.eat(TT_RPAREN)
        body = self.parse_block()
        return BladeNode(None, params, body)

    def parse_list(self):
        self.eat(TT_LBRACKET)
        self.skip_newlines()
        elements = []
        if self.peek().type != TT_RBRACKET:
            elements.append(self.parse_expr())
            while self.peek().type == TT_COMMA:
                self.advance()
                self.skip_newlines()
                if self.peek().type == TT_RBRACKET:
                    break
                elements.append(self.parse_expr())
        self.skip_newlines()
        self.eat(TT_RBRACKET)
        return ListNode(elements)

    def parse_dict(self):
        self.eat(TT_LBRACE)
        self.skip_newlines()
        pairs = []
        if self.peek().type != TT_RBRACE:
            key = self.parse_expr()
            self.eat(TT_COLON)
            val = self.parse_expr()
            pairs.append((key, val))
            while self.peek().type == TT_COMMA:
                self.advance()
                self.skip_newlines()
                if self.peek().type == TT_RBRACE:
                    break
                key = self.parse_expr()
                self.eat(TT_COLON)
                val = self.parse_expr()
                pairs.append((key, val))
        self.skip_newlines()
        self.eat(TT_RBRACE)
        return DictNode(pairs)

# ─────────────────────────────────────────────
#  RUNTIME VALUES / ENVIRONMENT
# ─────────────────────────────────────────────
class BreakSignal(Exception): pass
class ContinueSignal(Exception): pass
class ReturnSignal(Exception):
    def __init__(self, value): self.value = value
class SSharpError(Exception):
    def __init__(self, msg, line=0):
        self.msg  = msg
        self.line = line
        loc = f"[Line {line}] " if line else ""

        # Pick a warrior-flavoured message based on the error type
        msg_lower = msg.lower()
        if "undefined variable" in msg_lower or "undefined" in msg_lower:
            flavour = (
                f"The army searched the whole kingdom for '{msg.split(chr(39))[1] if chr(39) in msg else msg}',\n"
                f"      but no such warrior was found in these lands.\n"
                f"      Did thee forget to forge it first?"
            )
        elif "division by zero" in msg_lower or "divide by zero" in msg_lower or "can't divide" in msg_lower:
            flavour = (
                "The army tried to divide their forces by zero.\n"
                "      Even the greatest kings cannot split nothing.\n"
                "      Check thy divisor!"
            )
        elif "not callable" in msg_lower:
            flavour = (
                f"The army tried to call '{msg}' into battle,\n"
                f"      but it is no blade — it cannot be summoned thus."
            )
        elif "index" in msg_lower and "out of bounds" in msg_lower:
            flavour = (
                f"{msg}\n"
                f"      The army marched off the edge of the list!\n"
                f"      Remember, warrior — lists begin at position 0."
            )
        elif "key" in msg_lower and "not found" in msg_lower:
            flavour = (
                f"{msg}\n"
                f"      That key exists not within the vault.\n"
                f"      Use keys() to see what riches lie within."
            )
        elif "not a wield" in msg_lower or "is not a wield" in msg_lower:
            flavour = (
                f"{msg}\n"
                f"      Thee tried to summon something that bears no class.\n"
                f"      Wield it first, then summon it!"
            )
        elif "cannot convert" in msg_lower or "invalid literal" in msg_lower:
            flavour = (
                f"{msg}\n"
                f"      The army tried to transform something beyond their power.\n"
                f"      Check the value thee art trying to convert."
            )
        elif "takes" in msg_lower and "argument" in msg_lower:
            flavour = (
                f"{msg}\n"
                f"      Thy blade was given the wrong number of warriors.\n"
                f"      Count thy arguments and march again."
            )
        elif "operation error" in msg_lower:
            flavour = (
                f"{msg}\n"
                f"      The army attempted an impossible maneuver.\n"
                f"      Check that both sides of the battle are of equal kind."
            )
        elif "file not found" in msg_lower:
            flavour = (
                f"{msg}\n"
                f"      The scouts searched the whole kingdom but found no such scroll.\n"
                f"      Check thy file path and ride again."
            )
        else:
            flavour = (
                f"{msg}\n"
                f"      The army could not carry out this order.\n"
                f"      Rewrite thy command and try again."
            )

        super().__init__(f"\n  ⚔  {loc}Your army couldn't execute this action.\n      {flavour}\n")

class Environment:
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def get(self, name):
        if name in self.vars:
            return self.vars[name]
        if self.parent:
            return self.parent.get(name)
        raise SSharpError(f"the variable '{name}' has not been forged yet — use 'forge {name} = ...' first")

    def set(self, name, value):
        self.vars[name] = value

    def assign(self, name, value):
        if name in self.vars:
            self.vars[name] = value
            return
        if self.parent:
            self.parent.assign(name, value)
            return
        raise SSharpError(f"the variable '{name}' has not been forged yet — use 'forge {name} = ...' to create it")

class SSharpFunction:
    def __init__(self, name, params, body, closure):
        self.name = name or '<anonymous>'
        self.params = params
        self.body = body
        self.closure = closure

    def __repr__(self):
        return f"<blade {self.name}>"

class SSharpClass:
    def __init__(self, name, parent, methods, env):
        self.name = name
        self.parent = parent
        self.methods = methods  # dict name -> BladeNode
        self.env = env

    def __repr__(self):
        return f"<wield {self.name}>"

class SSharpInstance:
    def __init__(self, klass):
        self.klass = klass
        self.fields = {}

    def get_attr(self, name):
        if name in self.fields:
            return self.fields[name]
        # look up method
        klass = self.klass
        while klass:
            if name in klass.methods:
                fn = klass.methods[name]
                # bind self
                return BoundMethod(self, fn, klass.env)
            klass = klass.parent
        raise SSharpError(f"this instance has no field or method called '{name}' — did you forget to set it in init?")

    def set_attr(self, name, value):
        self.fields[name] = value

    def __repr__(self):
        return f"<{self.klass.name} instance>"

class BoundMethod:
    def __init__(self, instance, func_node, closure):
        self.instance = instance
        self.func_node = func_node
        self.closure = closure

    def __repr__(self):
        return f"<bound method {self.func_node.name}>"

# ─────────────────────────────────────────────
#  BUILT-IN FUNCTIONS
# ─────────────────────────────────────────────
class BuiltinFunction:
    def __init__(self, name, fn):
        self.name = name
        self.fn = fn
    def __repr__(self):
        return f"<builtin {self.name}>"

def make_builtins():
    def b_len(args):
        if len(args) != 1: raise SSharpError("len() needs exactly 1 argument — the thing you want to measure")
        v = args[0]
        if isinstance(v, (list, dict, str)): return len(v)
        raise SSharpError(f"len() can only measure lists, dicts, and strings — not a {type(v).__name__}")

    def b_type(args):
        if len(args) != 1: raise SSharpError("type() takes 1 argument")
        v = args[0]
        if isinstance(v, bool): return "bool"
        if isinstance(v, int): return "int"
        if isinstance(v, float): return "float"
        if isinstance(v, str): return "str"
        if isinstance(v, list): return "list"
        if isinstance(v, dict): return "dict"
        if v is None: return "nil"
        if isinstance(v, SSharpFunction): return "blade"
        if isinstance(v, SSharpClass): return "wield"
        if isinstance(v, SSharpInstance): return v.klass.name
        return "unknown"

    def b_int(args):
        if len(args) != 1: raise SSharpError("int() needs exactly 1 argument to convert")
        try: return int(args[0])
        except: raise SSharpError(f"int() couldn't convert '{args[0]}' — make sure it looks like a whole number")

    def b_float(args):
        if len(args) != 1: raise SSharpError("float() needs exactly 1 argument to convert")
        try: return float(args[0])
        except: raise SSharpError(f"float() couldn't convert '{args[0]}' — make sure it looks like a decimal number")

    def b_str(args):
        if len(args) != 1: raise SSharpError("str() takes 1 argument")
        return ssharp_str(args[0])

    def b_bool(args):
        if len(args) != 1: raise SSharpError("bool() takes 1 argument")
        return ssharp_truthy(args[0])

    def b_range(args):
        if len(args) == 1: return list(range(int(args[0])))
        if len(args) == 2: return list(range(int(args[0]), int(args[1])))
        if len(args) == 3: return list(range(int(args[0]), int(args[1]), int(args[2])))
        raise SSharpError("range() needs 1, 2, or 3 arguments — range(stop), range(start,stop), or range(start,stop,step)")

    def b_input(args):
        prompt = args[0] if args else ""
        return input(ssharp_str(prompt))

    def b_append(args):
        if len(args) != 2: raise SSharpError("append() needs 2 arguments — the list and the item to add")
        if not isinstance(args[0], list): raise SSharpError("append() only works on lists — the first argument must be a list")
        args[0].append(args[1]); return args[0]

    def b_pop(args):
        if len(args) not in (1, 2): raise SSharpError("pop() needs 1 argument (the list) or 2 arguments (list and index)")
        if not isinstance(args[0], list): raise SSharpError("pop() only works on lists — the first argument must be a list")
        if len(args) == 2: return args[0].pop(int(args[1]))
        return args[0].pop()

    def b_keys(args):
        if len(args) != 1: raise SSharpError("keys() needs exactly 1 argument — the dict to inspect")
        if not isinstance(args[0], dict): raise SSharpError("keys() only works on dicts — the argument must be a dict (vault)")
        return list(args[0].keys())

    def b_values(args):
        if len(args) != 1: raise SSharpError("values() needs exactly 1 argument — the dict to inspect")
        if not isinstance(args[0], dict): raise SSharpError("values() only works on dicts — the argument must be a dict (vault)")
        return list(args[0].values())

    def b_sqrt(args):
        if len(args) != 1: raise SSharpError("sqrt() takes 1 argument")
        return math.sqrt(float(args[0]))

    def b_abs(args):
        if len(args) != 1: raise SSharpError("abs() takes 1 argument")
        return abs(args[0])

    def b_max(args):
        if not args: raise SSharpError("max() requires arguments")
        if len(args) == 1 and isinstance(args[0], list): return max(args[0])
        return max(args)

    def b_min(args):
        if not args: raise SSharpError("min() requires arguments")
        if len(args) == 1 and isinstance(args[0], list): return min(args[0])
        return min(args)

    def b_floor(args):
        if len(args) != 1: raise SSharpError("floor() takes 1 argument")
        return math.floor(args[0])

    def b_ceil(args):
        if len(args) != 1: raise SSharpError("ceil() takes 1 argument")
        return math.ceil(args[0])

    def b_round(args):
        if len(args) not in (1, 2): raise SSharpError("round() takes 1-2 arguments")
        if len(args) == 2: return round(args[0], int(args[1]))
        return round(args[0])

    def b_join(args):
        if len(args) != 2: raise SSharpError("join() takes 2 arguments: list, sep")
        return ssharp_str(args[1]).join(ssharp_str(x) for x in args[0])

    def b_split(args):
        if len(args) not in (1,2): raise SSharpError("split() takes 1-2 arguments")
        sep = ssharp_str(args[1]) if len(args) == 2 else None
        return ssharp_str(args[0]).split(sep)

    def b_upper(args):
        if len(args) != 1: raise SSharpError("upper() takes 1 argument")
        return ssharp_str(args[0]).upper()

    def b_lower(args):
        if len(args) != 1: raise SSharpError("lower() takes 1 argument")
        return ssharp_str(args[0]).lower()

    def b_contains(args):
        if len(args) != 2: raise SSharpError("contains() takes 2 arguments")
        return args[1] in args[0]

    def b_format(args):
        if not args: raise SSharpError("format() requires at least 1 argument")
        template = ssharp_str(args[0])
        rest = [ssharp_str(a) for a in args[1:]]
        try:
            result = template
            for val in rest:
                result = result.replace('{}', val, 1)
            return result
        except Exception as e:
            raise SSharpError(f"format() error: {e}")

    # ── ANSI COLOR HELPERS ──────────────────────
    ANSI = {
        'red':     '\033[91m', 'green':  '\033[92m',
        'yellow':  '\033[93m', 'blue':   '\033[94m',
        'magenta': '\033[95m', 'cyan':   '\033[96m',
        'white':   '\033[97m', 'orange': '\033[38;5;208m',
        'pink':    '\033[38;5;213m', 'gold': '\033[38;5;220m',
        'reset':   '\033[0m',  'bold':   '\033[1m',
        'dim':     '\033[2m',  'underline': '\033[4m',
    }
    def colorize(text, color):
        code = ANSI.get(color.lower())
        if not code: raise SSharpError(f"Unknown color: '{color}'. Try: red, green, yellow, blue, magenta, cyan, white, orange, pink, gold, bold, dim, underline")
        return f"{code}{text}{ANSI['reset']}"

    def b_red(args):
        if len(args) != 1: raise SSharpError("red() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'red')
    def b_green(args):
        if len(args) != 1: raise SSharpError("green() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'green')
    def b_yellow(args):
        if len(args) != 1: raise SSharpError("yellow() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'yellow')
    def b_blue(args):
        if len(args) != 1: raise SSharpError("blue() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'blue')
    def b_magenta(args):
        if len(args) != 1: raise SSharpError("magenta() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'magenta')
    def b_cyan(args):
        if len(args) != 1: raise SSharpError("cyan() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'cyan')
    def b_orange(args):
        if len(args) != 1: raise SSharpError("orange() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'orange')
    def b_pink(args):
        if len(args) != 1: raise SSharpError("pink() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'pink')
    def b_gold(args):
        if len(args) != 1: raise SSharpError("gold() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'gold')
    def b_bold(args):
        if len(args) != 1: raise SSharpError("bold() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'bold')
    def b_dim(args):
        if len(args) != 1: raise SSharpError("dim() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'dim')
    def b_underline(args):
        if len(args) != 1: raise SSharpError("underline() takes 1 argument")
        return colorize(ssharp_str(args[0]), 'underline')
    def b_color(args):
        if len(args) != 2: raise SSharpError("color() takes 2 arguments: text, color_name")
        return colorize(ssharp_str(args[0]), ssharp_str(args[1]))

    # ── FILE I/O ────────────────────────────────
    def b_read_file(args):
        if len(args) != 1: raise SSharpError("read_file() needs exactly 1 argument — the file path to read")
        try:
            with open(ssharp_str(args[0]), 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            raise SSharpError(f"the file '{args[0]}' doesn't exist — check the path or create it with write_file() first")
        except Exception as e:
            raise SSharpError(f"couldn't read '{args[0]}' — {e}")

    def b_write_file(args):
        if len(args) != 2: raise SSharpError("write_file() needs 2 arguments — the file path and the content to write")
        try:
            with open(ssharp_str(args[0]), 'w', encoding='utf-8') as f:
                f.write(ssharp_str(args[1]))
            return True
        except Exception as e:
            raise SSharpError(f"couldn't write to '{args[0]}' — {e}")

    def b_append_file(args):
        if len(args) != 2: raise SSharpError("append_file() needs 2 arguments — the file path and the content to append")
        try:
            with open(ssharp_str(args[0]), 'a', encoding='utf-8') as f:
                f.write(ssharp_str(args[1]))
            return True
        except Exception as e:
            raise SSharpError(f"couldn't append to '{args[0]}' — {e}")

    def b_file_exists(args):
        if len(args) != 1: raise SSharpError("file_exists() takes 1 argument: path")
        return os.path.exists(ssharp_str(args[0]))

    # ── RANDOM ──────────────────────────────────
    def b_random(args):
        if args: raise SSharpError("random() takes no arguments — just call it as random()")
        return random.random()

    def b_randint(args):
        if len(args) != 2: raise SSharpError("randint() needs 2 arguments — the min and max values, e.g. randint(1, 6)")
        return random.randint(int(args[0]), int(args[1]))

    def b_choice(args):
        if len(args) != 1: raise SSharpError("choice() needs exactly 1 argument — a list to pick from")
        if not isinstance(args[0], list) or len(args[0]) == 0:
            raise SSharpError("choice() needs a non-empty list to pick from")
        return random.choice(args[0])

    def b_shuffle(args):
        if len(args) != 1: raise SSharpError("shuffle() needs exactly 1 argument — the list to shuffle")
        if not isinstance(args[0], list): raise SSharpError("shuffle() only works on lists")
        result = args[0][:]
        random.shuffle(result)
        return result

    def b_sleep(args):
        if len(args) != 1: raise SSharpError("sleep() needs exactly 1 argument — the number of seconds to wait, e.g. sleep(1)")
        time.sleep(float(args[0]))
        return None

    builtins = {
        'len': b_len, 'type': b_type, 'int': b_int, 'float': b_float,
        'str': b_str, 'bool': b_bool, 'range': b_range, 'input': b_input,
        'append': b_append, 'pop': b_pop, 'keys': b_keys, 'values': b_values,
        'sqrt': b_sqrt, 'abs': b_abs, 'max': b_max, 'min': b_min,
        'floor': b_floor, 'ceil': b_ceil, 'round': b_round,
        'join': b_join, 'split': b_split, 'upper': b_upper, 'lower': b_lower,
        'contains': b_contains, 'format': b_format,
        # colors
        'red': b_red, 'green': b_green, 'yellow': b_yellow, 'blue': b_blue,
        'magenta': b_magenta, 'cyan': b_cyan, 'orange': b_orange,
        'pink': b_pink, 'gold': b_gold, 'bold': b_bold, 'dim': b_dim,
        'underline': b_underline, 'color': b_color,
        # file i/o
        'read_file': b_read_file, 'write_file': b_write_file,
        'append_file': b_append_file, 'file_exists': b_file_exists,
        # random
        'random': b_random, 'randint': b_randint,
        'choice': b_choice, 'shuffle': b_shuffle,
        # sleep
        'sleep': b_sleep,
    }
    env = Environment()
    for name, fn in builtins.items():
        env.set(name, BuiltinFunction(name, fn))
    return env

def ssharp_str(v):
    if v is None: return "nil"
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, list):
        return "[" + ", ".join(ssharp_str(x) for x in v) + "]"
    if isinstance(v, dict):
        pairs = ", ".join(f"{ssharp_str(k)}: {ssharp_str(val)}" for k, val in v.items())
        return "{" + pairs + "}"
    return str(v)

def ssharp_truthy(v):
    if v is None or v is False: return False
    if isinstance(v, (int, float)) and v == 0: return False
    if isinstance(v, str) and v == "": return False
    if isinstance(v, list) and len(v) == 0: return False
    return True

# ─────────────────────────────────────────────
#  INTERPRETER
# ─────────────────────────────────────────────
class Interpreter:
    def __init__(self):
        self.global_env = make_builtins()

    def run(self, ast):
        self.exec_block(ast, self.global_env)

    def exec_block(self, block, env):
        for stmt in block.stmts:
            self.exec(stmt, env)

    def exec(self, node, env):
        t = type(node)

        if t == BlockNode:
            self.exec_block(node, env)

        elif t == PassNode:
            pass

        elif t == ForgeNode:
            val = self.eval(node.value, env)
            env.set(node.name, val)

        elif t == AssignNode:
            val = self.eval(node.value, env)
            env.assign(node.name, val)

        elif t == IndexAssignNode:
            obj = self.eval(node.obj, env)
            idx = self.eval(node.index, env)
            val = self.eval(node.value, env)
            if isinstance(obj, list):
                obj[int(idx)] = val
            elif isinstance(obj, dict):
                obj[idx] = val
            else:
                raise SSharpError("you can only index-assign on a list or dict, not on this type")

        elif t == DotAssignNode:
            obj = self.eval(node.obj, env)
            val = self.eval(node.value, env)
            if isinstance(obj, SSharpInstance):
                obj.set_attr(node.attr, val)
            else:
                raise SSharpError(f"you can only set fields on a class instance — {type(obj).__name__} doesn't have fields")

        elif t == ShoutNode:
            val = self.eval(node.expr, env)
            if node.newline:
                print(ssharp_str(val))
            else:
                print(ssharp_str(val), end='')

        elif t == StrikeNode:
            if ssharp_truthy(self.eval(node.cond, env)):
                child_env = Environment(env)
                self.exec_block(node.then, child_env)
            else:
                hit = False
                for (pcond, pbody) in node.parries:
                    if ssharp_truthy(self.eval(pcond, env)):
                        child_env = Environment(env)
                        self.exec_block(pbody, child_env)
                        hit = True
                        break
                if not hit and node.dodge:
                    child_env = Environment(env)
                    self.exec_block(node.dodge, child_env)

        elif t == ChargeNode:
            while ssharp_truthy(self.eval(node.cond, env)):
                loop_env = Environment(env)
                try:
                    self.exec_block(node.body, loop_env)
                except BreakSignal:
                    break
                except ContinueSignal:
                    continue

        elif t == MarchNode:
            iterable = self.eval(node.iterable, env)
            if isinstance(iterable, str):
                iterable = list(iterable)
            for item in iterable:
                loop_env = Environment(env)
                loop_env.set(node.var, item)
                try:
                    self.exec_block(node.body, loop_env)
                except BreakSignal:
                    break
                except ContinueSignal:
                    continue

        elif t == BladeNode:
            fn = SSharpFunction(node.name, node.params, node.body, env)
            if node.name:
                env.set(node.name, fn)
            return fn

        elif t == WieldNode:
            parent = None
            if node.parent:
                parent = env.get(node.parent)
                if not isinstance(parent, SSharpClass):
                    raise SSharpError(f"'{node.parent}' has not been wielded as a class — make sure you 'wield {node.parent}' before inheriting it")
            methods = {}
            for stmt in node.body.stmts:
                if isinstance(stmt, BladeNode):
                    methods[stmt.name] = stmt
            klass = SSharpClass(node.name, parent, methods, env)
            env.set(node.name, klass)

        elif t == ThrustNode:
            val = self.eval(node.value, env)
            raise ReturnSignal(val)

        elif t == SheatheNode:
            raise BreakSignal()

        elif t == RestNode:
            raise ContinueSignal()

        elif t == TryNode:
            try:
                block_env = Environment(env)
                self.exec_block(node.try_block, block_env)
            except SSharpError as e:
                catch_env = Environment(env)
                catch_env.set(node.catch_var, e.msg)
                self.exec_block(node.catch_block, catch_env)

        elif t == RaiseNode:
            msg = ssharp_str(self.eval(node.expr, env))
            raise SSharpError(msg)

        elif t == DuelNode:
            val = self.eval(node.expr, env)
            matched = False
            for (case_expr, case_body) in node.cases:
                case_val = self.eval(case_expr, env)
                if val == case_val:
                    self.exec_block(case_body, Environment(env))
                    matched = True
                    break
            if not matched and node.default:
                self.exec_block(node.default, Environment(env))

        else:
            # eval as expression
            self.eval(node, env)

    def eval(self, node, env):
        t = type(node)

        if t == NumberNode:
            return node.value
        elif t == StringNode:
            return node.value
        elif t == BoolNode:
            return node.value
        elif t == NilNode:
            return None
        elif t == IdentNode:
            return env.get(node.name)

        elif t == BinOpNode:
            left = self.eval(node.left, env)
            right = self.eval(node.right, env)
            op = node.op
            try:
                if op == '+':
                    if isinstance(left, str) or isinstance(right, str):
                        return ssharp_str(left) + ssharp_str(right)
                    if isinstance(left, list) and isinstance(right, list):
                        return left + right
                    return left + right
                elif op == '-': return left - right
                elif op == '*':
                    # string * int  or  int * string
                    if isinstance(left, str) and isinstance(right, int):
                        return left * right
                    if isinstance(left, int) and isinstance(right, str):
                        return right * left
                    return left * right
                elif op == '/':
                    if right == 0: raise SSharpError("you can't divide by zero — even in battle, that's impossible")
                    return left / right
                elif op == '%': return left % right
                elif op == '**': return left ** right
                elif op == '==': return left == right
                elif op == '!=': return left != right
                elif op == '<':  return left < right
                elif op == '>':  return left > right
                elif op == '<=': return left <= right
                elif op == '>=': return left >= right
                elif op == 'and': return left if not ssharp_truthy(left) else right
                elif op == 'or':  return left if ssharp_truthy(left) else right
            except SSharpError:
                raise
            except Exception as e:
                raise SSharpError(f"the operation failed — {e}. Check your types (e.g. can't subtract text from a number)")

        elif t == UnaryOpNode:
            val = self.eval(node.node, env)
            if node.op == '-': return -val
            if node.op == 'not': return not ssharp_truthy(val)

        elif t == AssignNode:
            val = self.eval(node.value, env)
            if node.declare:
                env.set(node.name, val)
            else:
                env.assign(node.name, val)
            return val

        elif t == CallNode:
            callee = self.eval(node.callee, env)
            args = [self.eval(a, env) for a in node.args]
            return self.call(callee, args, env)

        elif t == SummonNode:
            klass = env.get(node.class_name)
            if not isinstance(klass, SSharpClass):
                raise SSharpError(f"'{node.class_name}' is not a wield — you can only summon from a class defined with 'wield'")
            instance = SSharpInstance(klass)
            args = [self.eval(a, env) for a in node.args]
            # call init if present
            k = klass
            while k:
                if 'init' in k.methods:
                    fn_node = k.methods['init']
                    fn_env = Environment(k.env)
                    fn_env.set('self', instance)
                    for i, p in enumerate(fn_node.params):
                        if p == 'self': continue
                        fn_env.set(p, args[i - 1] if i > 0 else (args[i] if i < len(args) else None))
                    # rebuild properly
                    fn_env2 = Environment(k.env)
                    fn_env2.set('self', instance)
                    real_params = [p for p in fn_node.params if p != 'self']
                    for i, p in enumerate(real_params):
                        fn_env2.set(p, args[i] if i < len(args) else None)
                    try:
                        self.exec_block(fn_node.body, fn_env2)
                    except ReturnSignal:
                        pass
                    break
                k = k.parent
            return instance

        elif t == ListNode:
            return [self.eval(e, env) for e in node.elements]

        elif t == DictNode:
            d = {}
            for k_expr, v_expr in node.pairs:
                k = self.eval(k_expr, env)
                v = self.eval(v_expr, env)
                d[k] = v
            return d

        elif t == IndexNode:
            obj = self.eval(node.obj, env)
            idx = self.eval(node.index, env)
            try:
                if isinstance(obj, (list, str)):
                    return obj[int(idx)]
                elif isinstance(obj, dict):
                    return obj[idx]
                else:
                    raise SSharpError(f"you can't index into a {type(obj).__name__} — only lists, strings and dicts can be indexed")
            except IndexError:
                raise SSharpError(f"index {idx} is out of bounds — the list only has {len(obj)} item(s), remember lists start at 0!")
            except KeyError:
                raise SSharpError(f"the key '{idx}' doesn't exist in this dict — check your spelling or add it first")

        elif t == DotNode:
            obj = self.eval(node.obj, env)
            if isinstance(obj, SSharpInstance):
                return obj.get_attr(node.attr)
            elif isinstance(obj, SSharpClass):
                if node.attr in obj.methods:
                    return SSharpFunction(node.attr, obj.methods[node.attr].params,
                                         obj.methods[node.attr].body, obj.env)
                raise SSharpError(f"the class '{obj.name}' has no method or field '{node.attr}' — check for typos or add it to your wield block")
            else:
                raise SSharpError(f"you can't use dot notation on a {type(obj).__name__} — only class instances have fields and methods")

        elif t == BladeNode:
            fn = SSharpFunction(node.name, node.params, node.body, env)
            if node.name:
                env.set(node.name, fn)
            return fn

        else:
            raise SSharpError(f"Unknown node type: {t.__name__}")

        return None

    def call(self, callee, args, env):
        if isinstance(callee, BuiltinFunction):
            return callee.fn(args)

        elif isinstance(callee, SSharpFunction):
            fn_env = Environment(callee.closure)
            for i, param in enumerate(callee.params):
                fn_env.set(param, args[i] if i < len(args) else None)
            try:
                self.exec_block(callee.body, fn_env)
            except ReturnSignal as r:
                return r.value
            return None

        elif isinstance(callee, BoundMethod):
            fn_node = callee.func_node
            fn_env = Environment(callee.closure)
            fn_env.set('self', callee.instance)
            real_params = [p for p in fn_node.params if p != 'self']
            for i, param in enumerate(real_params):
                fn_env.set(param, args[i] if i < len(args) else None)
            try:
                self.exec_block(fn_node.body, fn_env)
            except ReturnSignal as r:
                return r.value
            return None

        else:
            raise SSharpError(f"'{callee}' cannot be called like a blade — it's a {type(callee).__name__}, not a function")

# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
def run_source(source, filename="<script>"):
    try:
        lexer = Lexer(source)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        ast = parser.parse()
        interpreter = Interpreter()
        interpreter.run(ast)
    except (LexerError, ParseError, SSharpError) as e:
        print(f"\n{e}", file=sys.stderr)
        sys.exit(1)

# ─────────────────────────────────────────────
#  THE BOOK
# ─────────────────────────────────────────────

BOOK_CHAPTERS = [
    {
        "title": "I — Introduction",
        "content": """
  Welcome to S# (Sword Sharp)!

  S# is a programming language where every concept has a warrior name.
  You FORGE variables, define BLADES (functions), STRIKE conditions,
  and WIELD classes.

  Your first program:

    shout "Hail, warrior!"

  Lines starting with ~ are COMMENTS — notes for humans, ignored by S#:

    ~ This is a comment
    shout "This gets printed!"

  TIP: Type any S# code at the ⚔  > prompt and press Enter to run it!
"""
    },
    {
        "title": "II — Variables (forge)",
        "content": """
  Variables are named boxes that store values.
  Use FORGE to create one:

    forge name  = "Roland"
    forge level = 15
    forge speed = 3.7
    forge alive = true
    forge empty = nil

  Types of values:
    "text like this"   → string (text)
    42, -7             → int (whole number)
    3.14, 0.5          → float (decimal)
    true / false       → bool
    nil                → nothing/empty

  To CHANGE a variable (no forge needed):

    forge hp = 100
    hp = hp - 30
    shout hp           ~ prints 70

  TRY IT:
    forge name = "warrior"
    shout "Hello, " + name + "!"
"""
    },
    {
        "title": "III — Printing (shout / whisper)",
        "content": """
  SHOUT prints something and moves to a new line.
  WHISPER prints without moving to a new line.

    shout "Hello!"         ~ Hello!
    whisper "A "
    whisper "B "
    shout "C"              ~ A B C  (all on one line)

  Joining text and numbers with +:

    forge hp = 75
    shout "HP: " + str(hp)    ~ HP: 75

  You must use str() to convert numbers to text before joining!

  Using format() for cleaner output:

    forge name = "Aria"
    forge level = 12
    shout format("{} is level {}!", name, str(level))
    ~ prints: Aria is level 12!

  Each {} gets replaced with the next value you give format().

  TRY IT:
    forge name = "warrior"
    forge gold = 500
    shout format("{} has {} gold!", name, str(gold))
"""
    },
    {
        "title": "IV — Math & Numbers",
        "content": """
  S# supports all standard math:

    forge a = 10
    forge b = 3

    shout a + b      ~ 13   (addition)
    shout a - b      ~ 7    (subtraction)
    shout a * b      ~ 30   (multiplication)
    shout a / b      ~ 3.33 (division)
    shout a % b      ~ 1    (remainder after dividing)
    shout a ** b     ~ 1000 (power/exponent)

  The % (modulo) gives the REMAINDER. Useful for checking even/odd:

    forge n = 8
    strike n % 2 == 0 {
        shout str(n) + " is even"
    }

  Math helper functions:

    sqrt(16)          ~ 4.0  (square root)
    abs(-42)          ~ 42   (make positive)
    floor(3.9)        ~ 3    (round down)
    ceil(3.1)         ~ 4    (round up)
    round(3.14159, 2) ~ 3.14 (round to 2 decimals)
    max(3, 7, 1)      ~ 7
    min(3, 7, 1)      ~ 1

  TRY IT:
    shout sqrt(144)
    shout max(10, 55, 3, 22)
"""
    },
    {
        "title": "V — Conditions (strike / parry / dodge)",
        "content": """
  Use STRIKE to check if something is true.
  PARRY for extra checks. DODGE if nothing matched.

    forge hp = 45

    strike hp >= 80 {
        shout "Healthy!"
    } parry hp >= 40 {
        shout "Wounded."
    } parry hp >= 10 {
        shout "Critical!"
    } dodge {
        shout "Defeated..."
    }
    ~ prints: Wounded.

  Comparison operators:
    ==   equal to
    !=   not equal to
    <    less than
    >    greater than
    <=   less than or equal
    >=   greater than or equal

  Combine conditions:
    and  → both must be true
    or   → at least one must be true
    not  → flips true/false

    forge hp   = 60
    forge mana = 5

    strike hp > 50 and mana > 20 {
        shout "Ready to cast!"
    } dodge {
        shout "Not enough mana."
    }

  TRY IT:
    forge score = 87
    strike score >= 90 { shout "A" } parry score >= 80 { shout "B" } dodge { shout "C" }
"""
    },
    {
        "title": "VI — Loops (charge / march)",
        "content": """
  CHARGE repeats while something is true (like 'while'):

    forge i = 1
    charge i <= 5 {
        shout "Strike " + str(i)
        i = i + 1
    }
    ~ prints: Strike 1, Strike 2 ... Strike 5

  MARCH goes through each item in a list (like 'for each'):

    forge weapons = ["Sword", "Axe", "Bow"]
    march w in weapons {
        shout "Wielding: " + w
    }

  MARCH with range() to loop a number of times:

    march i in range(5) {
        shout i
    }
    ~ prints: 0 1 2 3 4

    range(5)       → [0, 1, 2, 3, 4]
    range(2, 8)    → [2, 3, 4, 5, 6, 7]
    range(0,10,2)  → [0, 2, 4, 6, 8]

  Loop control:
    sheathe  → stop the loop immediately (break)
    rest     → skip to the next loop turn (continue)

  TRY IT:
    march i in range(1, 6) { shout "Round " + str(i) }
"""
    },
    {
        "title": "VII — Functions (blade)",
        "content": """
  A BLADE is a reusable block of code with a name.
  Use THRUST to return a value from it.

    blade greet(name) {
        shout "Hail, " + name + "!"
    }

    greet("Roland")    ~ Hail, Roland!
    greet("Aria")      ~ Hail, Aria!

  Returning values with thrust:

    blade add(a, b) {
        thrust a + b
    }

    shout str(add(10, 5))    ~ 15

  Blades can call themselves (recursion):

    blade factorial(n) {
        strike n <= 1 { thrust 1 }
        thrust n * factorial(n - 1)
    }

    shout factorial(6)    ~ 720

  Blades are first-class — store them in variables:

    blade double(x) { thrust x * 2 }
    forge fn = double
    shout fn(7)    ~ 14

  TRY IT:
    blade square(x) { thrust x * x }
    shout str(square(9))
"""
    },
    {
        "title": "VIII — Lists",
        "content": """
  A LIST holds multiple values in order.

    forge party = ["Warrior", "Mage", "Rogue"]

  Access by position (starts at 0!):

    shout party[0]    ~ Warrior
    shout party[1]    ~ Mage
    shout party[2]    ~ Rogue

  Useful list operations:

    len(party)         ~ 3 (how many items)
    append(party, "Paladin")   ~ add to end
    pop(party)         ~ remove and return last item
    pop(party, 0)      ~ remove item at position 0
    contains(party, "Mage")    ~ true/false

  Loop through a list:

    march member in party {
        shout member
    }

  Lists can hold any type — even mixed:

    forge mixed = [42, "hello", true, 3.14]

  TRY IT:
    forge nums = [10, 20, 30, 40, 50]
    shout "Length: " + str(len(nums))
    march n in nums { shout n }
"""
    },
    {
        "title": "IX — Dictionaries",
        "content": """
  A DICTIONARY stores values with names (keys).
  Like a character sheet — access by property name.

    forge hero = {
        "name": "Aria",
        "class": "Rogue",
        "level": 15,
        "hp": 240
    }

    shout hero["name"]           ~ Aria
    shout str(hero["level"])     ~ 15

  Add or change entries:

    hero["level"] = 16
    hero["gold"]  = 500

  Loop through all keys:

    march key in keys(hero) {
        shout key + ": " + str(hero[key])
    }

  Useful dict functions:

    keys(d)      ~ list of all key names
    values(d)    ~ list of all values
    len(d)       ~ number of entries

  TRY IT:
    forge stats = {"hp": 100, "mp": 50, "gold": 300}
    march k in keys(stats) { shout k + " = " + str(stats[k]) }
"""
    },
    {
        "title": "X — Classes (wield / summon)",
        "content": """
  A WIELD (class) is a blueprint for creating objects.
  Design it once, SUMMON as many copies as you need.

    wield Dragon {
        blade init(self, name, hp) {
            self.name = name
            self.hp   = hp
        }

        blade roar(self) {
            shout self.name + " ROARS!"
        }

        blade take_hit(self, dmg) {
            self.hp = self.hp - dmg
            shout self.name + " has " + str(self.hp) + " HP left."
        }
    }

    forge d = summon Dragon("Ignatharax", 300)
    d.roar()
    d.take_hit(50)

  INIT runs automatically when you summon. SELF refers to
  the current object. Set fields with self.fieldname = value.

  INHERITANCE — one class extends another:

    wield Elder inherit Dragon {
        blade init(self, name) {
            self.name = name
            self.hp   = 999
            self.age  = 1000
        }
    }

  TRY IT (paste this in):
    wield Coin {
        blade init(self, value) { self.value = value }
        blade describe(self) { shout "Worth " + str(self.value) + " gold." }
    }
    forge c = summon Coin(50)
    c.describe()
"""
    },
    {
        "title": "XI — Error Handling (try / catch / raise)",
        "content": """
  Use TRY/CATCH to handle errors without crashing.

    try {
        forge x = 10 / 0
    } catch err {
        shout "Caught: " + err
    }
    ~ prints: Caught: Division by zero

  The variable after CATCH (here: err) holds the error message.

  RAISE throws your own error:

    blade check_age(age) {
        strike age < 0 {
            raise "Age cannot be negative!"
        }
        shout "Age is valid: " + str(age)
    }

    try {
        check_age(-5)
    } catch err {
        shout "Error: " + err
    }

  Program continues normally after a caught error.

  TRY IT:
    try { raise "Something went wrong!" } catch e { shout "Handled: " + e }
"""
    },
    {
        "title": "XII — Built-in Functions",
        "content": """
  These are always available — no setup needed.

  TYPE CONVERSION:
    str(42)          → "42"
    int("10")        → 10
    float("3.14")    → 3.14
    bool(0)          → false
    type("hello")    → "str"

  MATH:
    sqrt(x)          square root
    abs(x)           absolute value (make positive)
    floor(x)         round down
    ceil(x)          round up
    round(x, n)      round to n decimal places
    max(a, b, ...)   largest value
    min(a, b, ...)   smallest value

  STRINGS:
    upper("hello")          → "HELLO"
    lower("SWORD")          → "sword"
    len("blade")            → 5
    contains("sword","or")  → true
    split("a,b,c", ",")     → ["a","b","c"]
    join(["a","b"], "-")    → "a-b"
    format("Hi {}!", "Aria") → "Hi Aria!"

  LISTS:
    len(list)           number of items
    append(list, x)     add to end
    pop(list)           remove and return last
    pop(list, i)        remove at position i
    contains(list, x)   true if x is in list
    range(n)            [0, 1, ..., n-1]
    range(a, b)         [a, ..., b-1]
    range(a, b, step)   with custom step

  DICTS:
    keys(d)    list of keys
    values(d)  list of values
    len(d)     number of entries

  I/O:
    input("prompt")    read text from the user
"""
    },
    {
        "title": "XIII — Colors 🎨",
        "content": """
  S# can print in COLOR using built-in color functions.
  Just wrap any text in a color function!

  Available colors:
    red("text")       green("text")     yellow("text")
    blue("text")      magenta("text")   cyan("text")
    orange("text")    pink("text")      gold("text")

  Text styles:
    bold("text")      dim("text")       underline("text")

  Or use color() to choose dynamically:
    color("text", "red")

  Examples:

    shout red("DANGER!")
    shout green("Success!")
    shout gold("You found treasure!")
    shout bold("IMPORTANT MESSAGE")
    shout cyan("S# ") + yellow("is ") + gold("BUSSIN")

  Colors stack with other things:

    forge hp = 30
    strike hp < 50 {
        shout red("Warning: low HP! ") + str(hp)
    }

  TRY IT:
    shout gold("Welcome, ") + bold(cyan("warrior")) + gold("!")
    shout red("⚠") + " Low HP!"
    shout green("✓ Quest complete!")
"""
    },
    {
        "title": "XIV — Files 📁",
        "content": """
  S# can read and write files on your computer!

  WRITE a file (creates it if it doesn't exist):

    write_file("save.txt", "Hero: Roland\\nHP: 100")

  READ a file back:

    forge data = read_file("save.txt")
    shout data

  APPEND to a file (add to the end without erasing):

    append_file("log.txt", "Player logged in\\n")

  CHECK if a file exists:

    strike file_exists("save.txt") {
        shout "Save found!"
    } dodge {
        shout "No save file."
    }

  Example — a simple save system:

    blade save_game(name, hp, gold) {
        forge content = "name=" + name + "\\nhp=" + str(hp) + "\\ngold=" + str(gold)
        write_file("savegame.txt", content)
        shout green("Game saved!")
    }

    save_game("Roland", 85, 320)
    shout read_file("savegame.txt")

  TIP: Use \\n in strings to add line breaks in files.
"""
    },
    {
        "title": "XV — Random 🎲",
        "content": """
  S# has built-in random number tools — perfect for games!

  RANDOM — a decimal between 0 and 1:
    shout random()          ~ e.g. 0.7431...

  RANDINT — a whole number in a range:
    shout randint(1, 6)     ~ like rolling a dice!
    shout randint(1, 100)   ~ random 1 to 100

  CHOICE — pick a random item from a list:
    forge loot = ["Gold", "Sword", "Potion", "Nothing"]
    shout choice(loot)

  SHUFFLE — randomize order of a list:
    forge deck = ["A", "B", "C", "D", "E"]
    shout shuffle(deck)     ~ returns a new shuffled list

  Example — a dice roller:

    blade roll(sides) {
        forge result = randint(1, sides)
        shout gold("🎲 Rolled d") + str(sides) + gold(": ") + bold(str(result))
        thrust result
    }

    roll(6)
    roll(20)
    roll(100)

  Example — random enemy encounter:

    forge enemies = ["Goblin", "Orc", "Troll", "Dragon", "Ghost"]
    shout red("You encounter a ") + bold(choice(enemies)) + red("!")

  TRY IT:
    march i in range(5) { shout "Roll: " + str(randint(1, 20)) }
"""
    },
    {
        "title": "XVI — New Features ✨",
        "content": """
  S# v2.0 added three new language features!

  ── STRING MULTIPLY ────────────────────────────

  Multiply a string by a number to repeat it:

    shout "ha" * 3          ~ hahaha
    shout "-" * 40          ~ ----------------------------------------
    shout "⚔ " * 5         ~ ⚔ ⚔ ⚔ ⚔ ⚔

  Great for making borders and separators!

    shout gold("═" * 40)
    shout gold("  LEVEL UP!  ")
    shout gold("═" * 40)

  ── MULTI-LINE STRINGS ─────────────────────────

  Use triple quotes (\"\"\") for text that spans multiple lines:

    forge message = \"\"\"
    Dear warrior,
    Your quest begins today.
    May fortune favour you.
    \"\"\"
    shout message

  ── DUEL (match/switch) ────────────────────────

  DUEL checks a value against multiple options (cleaner than
  lots of parry chains):

    forge day = "Monday"
    duel day {
        edge "Monday"    { shout "Ugh, Mondays." }
        edge "Friday"    { shout "TGIF!!" }
        edge "Saturday"  { shout "Weekend!!" }
        dodge            { shout "Just another day." }
    }

  DUEL works with numbers too:

    forge level = 5
    duel level {
        edge 1  { shout "Novice" }
        edge 5  { shout "Adept" }
        edge 10 { shout "Master" }
        dodge   { shout "Unknown rank" }
    }

  ── SLEEP ──────────────────────────────────────

  Pause your program for dramatic effect:

    shout yellow("Loading")
    sleep(0.5)
    whisper "."
    sleep(0.5)
    whisper "."
    sleep(0.5)
    shout green("Done!")

  sleep() takes seconds — use decimals for shorter pauses:
    sleep(1)      ~ 1 second
    sleep(0.5)    ~ half a second
    sleep(0.1)    ~ very brief pause
"""
    },
]

def show_book():
    W = 60
    border = "═" * W

    def clear(): print("\n" * 2)

    def print_header():
        print(f"  ╔{border}╗")
        print(f"  ║{'📖  THE S# BOOK  — Sword Sharp':^{W}}║")
        print(f"  ╚{border}╝")
        print()

    while True:
        clear()
        print_header()
        print("  Chapters:\n")
        for i, ch in enumerate(BOOK_CHAPTERS):
            print(f"    [{i+1:>2}]  {ch['title']}")
        print()
        print("    [q]   Return to the REPL")
        print()

        choice = input("  ⚔  Open chapter: ").strip().lower()

        if choice in ('q', 'quit', 'exit', 'back'):
            print("\n  Closing the Book. Back to the forge!\n")
            break

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(BOOK_CHAPTERS):
                ch = BOOK_CHAPTERS[idx]
                clear()
                print(f"\n  ╔{border}╗")
                print(f"  ║  {ch['title']:<{W-2}}║")
                print(f"  ╚{border}╝")
                print(ch['content'])
                input("  Press Enter to return to the Book menu...")
            else:
                print("  ⚔  No such chapter. Try again.")
                input("  Press Enter...")
        except ValueError:
            print("  ⚔  Type a chapter number or q to go back.")
            input("  Press Enter...")

def repl():
    print("  ██████╗  ██╗  ██╗")
    print(" ██╔════╝  ██║  ██║")
    print(" ╚█████╗   ███████║  #  (Sword Sharp)")
    print("  ╚═══██╗  ██╔══██║")
    print(" ██████╔╝  ██║  ██║")
    print(" ╚═════╝   ╚═╝  ╚═╝  v2.0  🔥 BUSSIN EDITION")
    print()
    print("Forge your code. Wield your functions. ⚔")
    print("New: colors · files · random · sleep · duel · \"x\" * 3 · \"\"\"multi-line\"\"\"")
    print("Type 'book' to open the S# Book.")
    print("Type 'quit' or 'exit' to sheathe the REPL.\n")

    interpreter = Interpreter()
    while True:
        try:
            line = input("⚔  > ")
        except (EOFError, KeyboardInterrupt):
            print("\nFarewell, warrior.")
            break
        if line.strip() in ('quit', 'exit', 'sheathe'):
            print("Farewell, warrior.")
            break
        if line.strip() == 'book':
            show_book()
            continue
        if not line.strip():
            continue
        try:
            lexer = Lexer(line)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            ast = parser.parse()
            for stmt in ast.stmts:
                result = None
                try:
                    result = interpreter.exec(stmt, interpreter.global_env)
                    if result is None:
                        result = interpreter.eval(stmt, interpreter.global_env) if False else None
                except (LexerError, ParseError, SSharpError) as e:
                    print(f"\n{e}\n")
        except (LexerError, ParseError, SSharpError) as e:
            print(f"\n{e}\n")

if __name__ == '__main__':
    if len(sys.argv) > 1:
        filepath = sys.argv[1]
        try:
            with open(filepath, 'r') as f:
                source = f.read()
            run_source(source, filepath)
        except FileNotFoundError:
            print(f"Error: File not found: {filepath}", file=sys.stderr)
            sys.exit(1)
    else:
        repl()
