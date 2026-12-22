import ast
import operator
import re
import tkinter as tk

OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
       ast.Mult: operator.mul, ast.Div: operator.truediv}
LAST = r"(\d+(\.\d*)?(e[+-]?\d+)?|\.\d+)"


def solve(node):
    """Safely calculate a parsed expression (numbers and + - * / only)."""
    if isinstance(node, ast.Constant):
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](solve(node.left), solve(node.right))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -solve(node.operand)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.UAdd):
        return solve(node.operand)
    raise ValueError("invalid input")


def calculate(text):
    text = text.replace("×", "*").replace("÷", "/").replace("−", "-")
    text = re.sub(r"(?<![\d.])0+(?=\d)", "", text)  # 007 -> 7
    return f"{solve(ast.parse(text, mode='eval').body):.12g}"


def edit(expr, key):
    """Return the new expression after a key press."""
    if key == "C":
        return ""
    if key == "⌫":
        return expr[:-1]
    if key == "CE":
        return re.sub(LAST + r"$|\(-" + LAST + r"\)$", "", expr)
    if key == "±":
        negative = re.search(r"\(-" + LAST + r"\)$", expr)
        if negative:
            return expr[:negative.start()] + negative.group(1)
        number = re.search(LAST + r"$", expr)
        if number:
            return expr[:number.start()] + "(-" + number.group() + ")"
        return expr
    if key == "%":
        number = re.search(LAST + r"$", expr)
        if number:
            value = f"{float(number.group()) / 100:.12g}"
            return expr[:number.start()] + value
        return expr
    if key == ".":
        current = re.search(r"[\d.]*$", expr).group()
        if "." in current:
            return expr
        return expr + ("." if current else "0.")
    if key in "+−×÷" and expr and expr[-1] in "+−×÷":
        return expr[:-1] + key
    return expr + key


def press(key):
    global done
    expr = entry.get()
    if key == "=":
        if not expr:
            return
        try:
            result.set(calculate(expr))
            done = True
        except ZeroDivisionError:
            result.set("Cannot divide by zero")
        except (SyntaxError, ValueError, OverflowError):
            result.set("Invalid input")
        return
    if done:  # after an answer, continue from it or start fresh
        if key.isdigit() or key in ".(":
            expr = ""
        elif key in "+−×÷%±":
            expr = result.get()
        done = False
    entry.set(edit(expr, key))
    result.set("")


def on_key(event):
    keys = {"*": "×", "/": "÷", "-": "−"}
    if event.keysym in ("Return", "KP_Enter"):
        press("=")
    elif event.keysym == "BackSpace":
        press("⌫")
    elif event.keysym == "Escape":
        press("C")
    elif event.char and event.char in "0123456789.+-*/()%":
        press(keys.get(event.char, event.char))


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Calculator")
    root.geometry("340x480")
    entry, result, done = tk.StringVar(), tk.StringVar(), False

    screen = tk.Frame(root, bg="#1b2a4a")
    screen.grid(row=0, column=0, columnspan=4, sticky="nsew")
    for var, size in ((entry, 16), (result, 24)):
        tk.Label(screen, textvariable=var, anchor="e", bg="#1b2a4a",
                 fg="white", font=("Arial", size)).pack(fill="x", padx=12, pady=6)

    rows = [["%", "CE", "C", "⌫"], ["7", "8", "9", "÷"], ["4", "5", "6", "×"],
            ["1", "2", "3", "−"], ["±", "0", ".", "+"], ["="]]
    for r, row in enumerate(rows, start=1):
        for c, key in enumerate(row):
            bg, fg = "white", "black"
            if key in "÷×−+=":
                bg, fg = "#2563eb", "white"
            elif key == "C":
                bg = "#ffb3bd"
            tk.Button(root, text=key, font=("Arial", 16), bg=bg, fg=fg,
                      command=lambda k=key: press(k)).grid(
                row=r, column=c, columnspan=4 if key == "=" else 1,
                sticky="nsew", padx=2, pady=2)

    for c in range(4):
        root.columnconfigure(c, weight=1, uniform="col")
    root.rowconfigure(0, weight=2)
    for r in range(1, 7):
        root.rowconfigure(r, weight=1)
    root.bind("<Key>", on_key)
    root.mainloop()