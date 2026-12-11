# Часть 1: Импорт библиотек и парсинг выражений
import tkinter as tk
from tkinter import ttk, messagebox
import math
import numpy as np
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import MultipleLocator

TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)


def parse_val(entry, default_val):
    text = entry.get().strip().replace(',', '.')
    return default_val if not text else float(text)


def parse_sym_expr(entry, default_str="(2*x - 5)*x**2"):
    text = entry.get().strip().replace(',', '.')
    text = text.replace('х', 'x').replace('Х', 'x').replace('у', 'y').replace('У', 'y')
    if not text:
        text = default_str
    local_dict = {'x': sp.Symbol('x'), 'y': sp.Symbol('y'), 'k': sp.Symbol('k')}
    return parse_expr(text, local_dict=local_dict, transformations=TRANSFORMS)


def parse_angle(entry, unit_cb, default_deg):
    text = entry.get().strip().replace(',', '.').replace('π', 'pi').lower()

# Часть 2: Табличные углы и отрисовка сетки тетради
    if not text:
        return default_deg, math.radians(default_deg)
    if 'pi' in text:
        rad = float(parse_expr(text, transformations=TRANSFORMS).evalf())
        return math.degrees(rad), rad
    val = float(text)
    return (math.degrees(val), val) if unit_cb.get() == "рад" else (val, math.radians(val))


EXACT_TABLE = {
    0: ("0", "1", "0", "не сущ."), 30: ("1/2", "√3/2", "√3/3", "√3"),
    45: ("√2/2", "√2/2", "1", "1"), 60: ("√3/2", "1/2", "√3", "√3/3"),
    90: ("1", "0", "не сущ.", "0"), 120: ("√3/2", "-1/2", "-√3", "-√3/3"),
    135: ("√2/2", "-√2/2", "-1", "-1"), 150: ("1/2", "-√3/2", "-√3/3", "-√3"),
    180: ("0", "-1", "0", "не сущ."), 270: ("-1", "0", "не сущ.", "0")
}


def get_exact_trig(deg):
    norm = round(deg) % 360
    return EXACT_TABLE.get(norm) if abs(deg - round(deg)) < 1e-6 else None


def copy_solution():
    if getattr(root, "plain_solution", ""):
        root.clipboard_clear()
        root.clipboard_append(root.plain_solution)


def draw_grid_paper(canvas_obj, width, height):

# Часть 3: Графические элементы корня, дробей и текста
    canvas_obj.delete("grid")
    for x in range(0, width, 22):
        canvas_obj.create_line(x, 0, x, height, fill="#dbeafe", tags="grid")
    for y in range(0, height, 22):
        canvas_obj.create_line(0, y, width, y, fill="#dbeafe", tags="grid")
    canvas_obj.create_line(42, 0, 42, height, fill="#fca5a5", width=1.5, tags="grid")


def draw_sqrt_expr(cv, x, y, prefix, radicand, suffix=""):
    f = ("Consolas", 11)
    cv.create_text(x, y, text=prefix, anchor="w", font=f, fill="#1e3a8a", tags="sol")
    cx = x + len(prefix) * 8.8
    cv.create_line(cx, y + 1, cx + 4, y + 7, cx + 9, y - 9, cx + 15 + len(radicand) * 8.8, y - 9, fill="#1e3a8a", width=1.5, tags="sol")
    cv.create_text(cx + 12, y, text=radicand, anchor="w", font=f, fill="#1e3a8a", tags="sol")
    cv.create_text(cx + 18 + len(radicand) * 8.8, y, text=suffix, anchor="w", font=f, fill="#1e3a8a", tags="sol")


def draw_frac_expr(cv, x, y, prefix, num, den, suffix=""):
    f = ("Consolas", 11)
    cv.create_text(x, y, text=prefix, anchor="w", font=f, fill="#1e3a8a", tags="sol")
    cx = x + len(prefix) * 8.8
    bw = max(len(num), len(den)) * 8.8 + 14
    cv.create_text(cx + bw / 2, y - 11, text=num, anchor="center", font=f, fill="#1e3a8a", tags="sol")
    cv.create_line(cx, y, cx + bw, y, fill="#1e3a8a", width=1.5, tags="sol")
    cv.create_text(cx + bw / 2, y + 12, text=den, anchor="center", font=f, fill="#1e3a8a", tags="sol")
    cv.create_text(cx + bw + 6, y, text=suffix, anchor="w", font=f, fill="#1e3a8a", tags="sol")


def write_line(cv, y, text, bold=False):
    f = ("Consolas", 11, "bold") if bold else ("Consolas", 11)

# Часть 4: Диспетчер всех разделов программы
    cv.create_text(52, y, text=text, anchor="w", font=f, fill="#1e3a8a", tags="sol")
    return y + 23


def fmt_math(expr):
    return str(expr).replace('**', '^').replace('*', '·').replace('sqrt', '√')


def solve_current():
    paper_canvas.delete("sol")
    sub = sub_var.get()
    try:
        if sub == "Квадратное (ax² + bx + c = 0)":
            solve_quadratic()
        elif sub == "Линейное (kx + b = 0)":
            solve_linear()
        elif sub == "Гипербола (k/x + b = 0)":
            solve_hyperbola()
        elif sub == "Формулы по углу α":
            solve_trig_formulas()
        elif sub == "Сложение и разность (α ± β)":
            solve_trig_add_sub()
        elif sub == "Триг. уравнения (sin x = a...)":
            solve_trig_eq()
        elif sub == "График волны (sin / cos / tg)":
            solve_trig_graph()
        elif sub == "Арифметическая прогрессия":
            solve_arith_prog()
        elif sub == "Геометрическая прогрессия":
            solve_geom_prog()

# Часть 5: Продолжение диспетчера и Производная / Дифференциал
        elif sub == "Производная и Дифференциал":
            solve_diff()
        elif sub == "Неопределенный интеграл":
            solve_indef_integral()
        elif sub == "Определенный интеграл":
            solve_def_integral()
        elif sub == "Предел функции (lim)":
            solve_limit()
        elif sub == "Сумма ряда (Σ)":
            solve_sigma_sum()
    except Exception as err:
        messagebox.showerror("Ошибка ввода", f"Проверьте формат выражения:\n{err}")


def solve_diff():
    x = sp.Symbol('x')
    expr = parse_sym_expr(entries["expr"], "x**3 - 3*x")
    x0 = parse_val(entries["x0"], 1.0)
    deriv = sp.diff(expr, x)
    val_f, val_d = float(expr.subs(x, x0).evalf()), float(deriv.subs(x, x0).evalf())
    y = write_line(paper_canvas, 22, f"Функция:  f(x) = {fmt_math(expr)}", bold=True)
    y = write_line(paper_canvas, y + 6, f"1. Производная:    f'(x) = {fmt_math(deriv)}")
    y = write_line(paper_canvas, y + 4, f"2. Дифференциал:   df = ({fmt_math(deriv)}) dx")
    y = write_line(paper_canvas, y + 4, f"3. В точке x₀={x0:g}:  f({x0:g}) = {val_f:g},  f'({x0:g}) = {val_d:g}")
    root.plain_solution = f"f'(x) = {fmt_math(deriv)}; df = ({fmt_math(deriv)}) dx"
    draw_plot("diff", [expr, deriv, x0, val_f], [], fmt_math(expr))

# Часть 6: Неопределенный и определенный интегралы
def solve_indef_integral():
    var_name = entries["dvar"].get()
    var_sym = sp.Symbol(var_name)
    expr = parse_sym_expr(entries["expr"], "(2*x - 5)*x**2")
    expanded = sp.expand(expr)
    antideriv = sp.integrate(expanded, var_sym)
    check = sp.simplify(sp.diff(antideriv, var_sym))
    y = write_line(paper_canvas, 22, f"Неопределенный интеграл по d{var_name}:", bold=True)
    y = write_line(paper_canvas, y + 6, f"   ∫ ({fmt_math(expr)}) d{var_name}", bold=True)
    if str(expanded) != str(expr):
        y = write_line(paper_canvas, y + 4, f"1. Раскрываем скобки:  ∫ ({fmt_math(expanded)}) d{var_name}")
    y = write_line(paper_canvas, y + 6, f"2. Первообразная F({var_name}) + C:", bold=True)
    y = write_line(paper_canvas, y, f"   F({var_name}) = {fmt_math(antideriv)} + C,  где C ∈ R")
    y = write_line(paper_canvas, y + 6, "3. Проверка дифференцированием:", bold=True)
    y = write_line(paper_canvas, y, f"   ({fmt_math(antideriv)} + C)' = {fmt_math(check)}")
    write_line(paper_canvas, y + 12, f"Ответ:  {fmt_math(antideriv)} + C", bold=True)
    root.plain_solution = f"∫({fmt_math(expr)})d{var_name} = {fmt_math(antideriv)} + C"
    draw_plot("indef_int", [expanded, antideriv, var_sym], [], fmt_math(expr))


def solve_def_integral():
    x = sp.Symbol('x')
    expr = parse_sym_expr(entries["expr"], "x**2")
    a_lim, b_lim = parse_val(entries["a"], 0.0), parse_val(entries["b"], 2.0)
    antideriv = sp.integrate(expr, x)
    val_int = float(sp.integrate(expr, (x, a_lim, b_lim)).evalf())
    y = write_line(paper_canvas, 22, f"Определенный интеграл на [{a_lim:g}; {b_lim:g}]:", bold=True)
    y = write_line(paper_canvas, y + 6, f"1. Первообразная:  F(x) = {fmt_math(antideriv)}")
    write_line(paper_canvas, y + 8, f"2. Ответ:  ∫[{a_lim:g}..{b_lim:g}] ({fmt_math(expr)}) dx = {val_int:g}", bold=True)
    draw_plot("def_int", [expr, a_lim, b_lim], [], fmt_math(expr))

# Часть 7: Предел, Сумма ряда и Линейное уравнение
def solve_limit():
    x = sp.Symbol('x')
    expr = parse_sym_expr(entries["expr"], "sin(x)/x")
    pt = sp.sympify(entries["pt"].get().strip().replace(',', '.') or "0")
    lim_val = sp.limit(expr, x, pt)
    y = write_line(paper_canvas, 22, "Вычисление предела функции:", bold=True)
    write_line(paper_canvas, y + 8, f"   lim (x → {fmt_math(pt)}) [ {fmt_math(expr)} ] = {fmt_math(lim_val)}", bold=True)
    pt_num = float(pt.evalf()) if pt.is_finite else 0.0
    lim_num = float(lim_val.evalf()) if lim_val.is_finite else 0.0
    draw_plot("limit", [expr, pt_num, lim_num, pt.is_finite and lim_val.is_finite], [], fmt_math(expr))


def solve_sigma_sum():
    k = sp.Symbol('k')
    expr = parse_sym_expr(entries["expr"], "k**2")
    m_val, n_val = int(parse_val(entries["m"], 1)), int(parse_val(entries["n"], 5))
    if n_val < m_val:
        return messagebox.showwarning("Внимание", "Верхний предел n ≥ m.")
    total = sp.summation(expr, (k, m_val, n_val))
    terms = [float(expr.subs(k, i).evalf()) for i in range(m_val, min(n_val + 1, m_val + 15))]
    y = write_line(paper_canvas, 22, f"Сумма ряда от k={m_val} до n={n_val} (a_k = {fmt_math(expr)}):", bold=True)
    write_line(paper_canvas, y + 8, f"Ответ:  Σ = {fmt_math(total)} ({float(total.evalf()):g})", bold=True)
    draw_plot("sigma", [terms, m_val], [], f"Σ ({fmt_math(expr)})")


def solve_linear():
    k, b = parse_val(entries["k"], 1.0), parse_val(entries["b"], 0.0)
    if k == 0:
        return messagebox.showwarning("Внимание", "k ≠ 0")
    func_str = f"{'' if k==1 else ('-' if k==-1 else f'{k:g}')}x" + (f" + {b:g}" if b > 0 else (f" - {abs(b):g}" if b < 0 else ""))

# Часть 8: Завершение линейного, Гипербола и Квадратное уравнение
    y = write_line(paper_canvas, 22, f"Уравнение:  {func_str} = 0", bold=True)
    xr = -b / k
    draw_frac_expr(paper_canvas, 52, y + 22, "x = ", f"{-b:g}", f"{k:g}", f" = {xr:g}")
    write_line(paper_canvas, y + 68, f"Ответ:  x = {xr:g}", bold=True)
    draw_plot("linear", [k, b], [xr], func_str)


def solve_hyperbola():
    k, b = parse_val(entries["k"], 1.0), parse_val(entries["b"], 0.0)
    if k == 0:
        return messagebox.showwarning("Внимание", "k ≠ 0")
    bp = f" + {b:g}" if b > 0 else (f" - {abs(b):g}" if b < 0 else "")
    y = write_line(paper_canvas, 22, f"Уравнение:  {k:g}/x{bp} = 0  (x ≠ 0)", bold=True)
    if b == 0:
        write_line(paper_canvas, y + 20, "Ответ:  корней нет", bold=True)
        return draw_plot("hyperbola", [k, b], [], f"({k:g}/x)")
    xr = -k / b
    draw_frac_expr(paper_canvas, 52, y + 22, "x = ", f"{k:g}", f"{-b:g}", f" = {xr:g}")
    write_line(paper_canvas, y + 68, f"Ответ:  x = {xr:g}", bold=True)
    draw_plot("hyperbola", [k, b], [xr], f"({k:g}/x){bp}")


def solve_quadratic():
    a, b, c = parse_val(entries["a"], 1.0), parse_val(entries["b"], 1.0), parse_val(entries["c"], 0.0)
    if a == 0:
        return messagebox.showwarning("Внимание", "a ≠ 0")
    b_abs = "" if abs(b) == 1 else f"{abs(b):g}"
    b_part = f" + {b_abs}x" if b > 0 else (f" - {b_abs}x" if b < 0 else "")
    c_part = f" + {c:g}" if c > 0 else (f" - {abs(c):g}" if c < 0 else "")
    func_str = f"{'' if a==1 else ('-' if a==-1 else f'{a:g}')}x²{b_part}{c_part}"

# Часть 9: Корни квадратного уравнения (в тетрадном виде) и Тригонометрия
    y = write_line(paper_canvas, 22, f"Уравнение:  {func_str} = 0", bold=True)
    D = b**2 - 4 * a * c
    y = write_line(paper_canvas, y + 4, f"a = {a:g},  b = {b:g},  c = {c:g}   =>   D = {D:g}")
    a_fmt = f"({a:g})" if a < 0 else f"{a:g}"
    roots = []
    if D > 0:
        sq = math.sqrt(D)
        x1, x2 = (-b + sq) / (2 * a), (-b - sq) / (2 * a)
        roots = [x1, x2]
        draw_sqrt_expr(paper_canvas, 52, y + 8, "D > 0,  ", f"{D:g}", f" = {sq:g}")
        draw_frac_expr(paper_canvas, 52, y + 48, "x₁ = ", f"{-b:g} + {sq:g}", f"2·{a_fmt}", f" = {x1:g}")
        draw_frac_expr(paper_canvas, 52, y + 98, "x₂ = ", f"{-b:g} - {sq:g}", f"2·{a_fmt}", f" = {x2:g}")
        write_line(paper_canvas, y + 142, f"Ответ:  x₁ = {x1:g};  x₂ = {x2:g}", bold=True)
    elif D == 0:
        x1 = -b / (2 * a)
        roots = [x1]
        draw_frac_expr(paper_canvas, 52, y + 26, "x = ", f"{-b:g}", f"2·{a_fmt}", f" = {x1:g}")
        write_line(paper_canvas, y + 72, f"Ответ:  x = {x1:g}", bold=True)
    else:
        write_line(paper_canvas, y + 12, "Ответ:  D < 0, действительных корней нет", bold=True)
    draw_plot("quadratic", [a, b, c], roots, func_str)


def solve_trig_formulas():
    deg, rad = parse_angle(entries["deg"], entries["unit"], 30.0)
    ex = get_exact_trig(deg)
    y = write_line(paper_canvas, 20, f"Угол α = {deg:g}° = {rad:.4f} рад", bold=True)
    if ex:
        y = write_line(paper_canvas, y + 4, f"Табличные: sin α = {ex[0]}, cos α = {ex[1]}, tg α = {ex[2]}", bold=True)
    y = write_line(paper_canvas, y + 4, f"Значения:  sin α = {math.sin(rad):.4f}, cos α = {math.cos(rad):.4f}")


# Часть 10: Продолжение тригонометрии и прогрессии
    draw_plot("unit_circle", [rad, deg, ex], [], f"α = {deg:g}°")


def solve_trig_add_sub():
    ad, ar = parse_angle(entries["a_deg"], entries["unit"], 45.0)
    bd, br = parse_angle(entries["b_deg"], entries["unit"], 30.0)
    y = write_line(paper_canvas, 20, f"Углы: α = {ad:g}°,  β = {bd:g}°", bold=True)
    y = write_line(paper_canvas, y + 6, f"sin(α ± β):  + {math.sin(ar+br):.4f}   |   - {math.sin(ar-br):.4f}")
    y = write_line(paper_canvas, y + 6, f"cos(α ± β):  + {math.cos(ar+br):.4f}   |   - {math.cos(ar-br):.4f}")
    draw_plot("two_angles", [ar, br, ad, bd], [], "")


def solve_trig_eq():
    fn, val = entries["fn"].get(), parse_val(entries["val"], 0.5)
    y = write_line(paper_canvas, 22, f"Уравнение:  {fn}(x) = {val:g}", bold=True)
    if fn in ("sin", "cos") and abs(val) > 1:
        write_line(paper_canvas, y + 12, "Ответ:  решений нет", bold=True)
    else:
        ans = f"x = (-1)^k·arcsin({val:g}) + πk" if fn == "sin" else (f"x = ±arccos({val:g}) + 2πk" if fn == "cos" else f"x = arc{fn}({val:g}) + πk")
        write_line(paper_canvas, y + 12, f"Ответ:  {ans}, k ∈ Z", bold=True)
    draw_plot("trig_eq", [fn, val], [], f"{fn}(x) = {val:g}")


def solve_trig_graph():
    amp, w, fn = parse_val(entries["amp"], 1.0), parse_val(entries["w"], 1.0), entries["fn"].get()
    write_line(paper_canvas, 22, f"Функция:  y = {amp:g}·{fn}({w:g}x)", bold=True)
    draw_plot("trig_wave", [amp, w, fn], [], f"{amp:g}·{fn}({w:g}x)")


def solve_arith_prog():



# Часть 11: Прогрессии и графики интеграла / дифференциала
    a1, d, n = parse_val(entries["a1"], 1.0), parse_val(entries["d"], 2.0), int(parse_val(entries["n"], 5))
    an = a1 + d * (n - 1)
    sn = ((a1 + an) / 2) * n
    y = write_line(paper_canvas, 22, f"Арифм. прогрессия: a₁={a1:g}, d={d:g}, n={n}", bold=True)
    write_line(paper_canvas, y + 8, f"Ответ:  a_{n} = {an:g};   S_{n} = {sn:g}", bold=True)
    draw_plot("progression", [a1 + d * i for i in range(n)], [], "Арифм. прогрессия")


def solve_geom_prog():
    b1, q, n = parse_val(entries["b1"], 1.0), parse_val(entries["q"], 2.0), int(parse_val(entries["n"], 5))
    bn = b1 * (q ** (n - 1))
    sn = b1 * n if q == 1 else b1 * (q**n - 1) / (q - 1)
    y = write_line(paper_canvas, 22, f"Геом. прогрессия: b₁={b1:g}, q={q:g}, n={n}", bold=True)
    write_line(paper_canvas, y + 8, f"Ответ:  b_{n} = {bn:g};   S_{n} = {sn:g}", bold=True)
    draw_plot("progression", [b1 * (q ** i) for i in range(n)], [], "Геом. прогрессия")


def draw_plot(mode, params, roots, title_str):
    ax.clear()
    x = sp.Symbol('x')
    if mode == "indef_int":
        expr, antideriv, var_sym = params
        other_sym = sp.Symbol('y') if var_sym == x else x
        f_num = sp.lambdify(var_sym, expr.subs(other_sym, 1), "numpy")
        F_num = sp.lambdify(var_sym, antideriv.subs(other_sym, 1), "numpy")
        xs = np.linspace(-4, 4, 400)
        ax.plot(xs, np.broadcast_to(f_num(xs), xs.shape), color="#94a3b8", ls=":", lw=1.5, label=f"f({var_sym}) = {title_str}")
        for c_val, col in [(-2, "#93c5fd"), (0, "#2563eb"), (2, "#1d4ed8")]:
            ax.plot(xs, np.broadcast_to(F_num(xs), xs.shape) + c_val, color=col, lw=1.8, label=f"F({var_sym}) + ({c_val})")
        ax.axhline(0, color="black", lw=1)

# Часть 12: Графики матана, прогрессий и круга
        ax.axvline(0, color="black", lw=1)
        ax.grid(True, ls=":")
        ax.legend(loc="best", fontsize=8)
        return canvas.draw()

    if mode in ("diff", "def_int", "limit"):
        f_num = sp.lambdify(x, params[0], "numpy")
        xs = np.linspace(-4, 4, 400) if mode != "def_int" else np.linspace(min(params[1], params[2]) - 2, max(params[1], params[2]) + 2, 400)
        ax.plot(xs, np.broadcast_to(f_num(xs), xs.shape), color="#2563eb", lw=2, label=f"f(x) = {title_str}")
        if mode == "diff":
            d_num = sp.lambdify(x, params[1], "numpy")
            ax.plot(xs, np.broadcast_to(d_num(xs), xs.shape), color="#dc2626", ls="--", lw=1.8, label=f"f'(x) = {fmt_math(params[1])}")
        elif mode == "def_int":
            xf = np.linspace(params[1], params[2], 200)
            ax.fill_between(xf, np.broadcast_to(f_num(xf), xf.shape), color="#93c5fd", alpha=0.5, label="Площадь")
        elif mode == "limit" and params[3]:
            ax.scatter([params[1]], [params[2]], facecolors='white', edgecolors='#dc2626', s=70, lw=2, zorder=6)
        ax.axhline(0, color="black", lw=1)
        ax.axvline(0, color="black", lw=1)
        ax.grid(True, ls=":")
        ax.legend(loc="best", fontsize=8.5)
        return canvas.draw()

    if mode in ("sigma", "progression"):
        vals = params[0] if mode == "sigma" else params
        st = params[1] if mode == "sigma" else 1
        ax.stem(list(range(st, st + len(vals))), vals, linefmt="#2563eb", markerfmt="bo", basefmt="k-")
        ax.xaxis.set_major_locator(MultipleLocator(1))
        ax.grid(True, ls="--", alpha=0.6)
        return canvas.draw()


# Часть 13а: Тригонометрический круг с точками и значениями на осях
    draw_other_plots(mode, params, roots, title_str)


def draw_circle_points(mode, params):
    ang = np.linspace(0, 2 * np.pi, 300)
    ax.plot(np.cos(ang), np.sin(ang), color="#94a3b8", lw=1.5)
    ax.axhline(0, color="black", lw=1)
    ax.axvline(0, color="black", lw=1)
    for ox, oy, txt in [(1, 0, "1"), (-1, 0, "-1"), (0, 1, "1"), (0, -1, "-1")]:
        ax.scatter([ox], [oy], color="#64748b", s=25, zorder=4)
        ax.annotate(txt, (ox, oy), textcoords="offset points", xytext=(5, 4), fontsize=8, color="#475569")

    if mode == "unit_circle":
        rad, deg, ex = params
        px, py = math.cos(rad), math.sin(rad)
        c_lbl = ex[1] if ex else f"{px:.2f}"
        s_lbl = ex[0] if ex else f"{py:.2f}"
        ax.plot([0, px], [0, py], color="#2563eb", lw=2.2, label=f"α = {deg:g}°")
        ax.plot([px, px], [0, py], color="#dc2626", ls="--", lw=1.2, label=f"sin α = {s_lbl}")
        ax.plot([0, px], [py, py], color="#16a34a", ls="--", lw=1.2, label=f"cos α = {c_lbl}")
        ax.scatter([px], [py], color="#2563eb", s=65, zorder=7)
        ax.scatter([px, 0], [0, py], color=["#16a34a", "#dc2626"], s=45, zorder=6)
        ax.annotate(f"({c_lbl}; {s_lbl})", (px, py), textcoords="offset points", xytext=(8 if px >= 0 else -8, 8 if py >= 0 else -14), ha='left' if px >= 0 else 'right', fontsize=8.5, fontweight='bold', color="#1e3a8a", bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#93c5fd", alpha=0.9))
        ax.annotate(c_lbl, (px, 0), textcoords="offset points", xytext=(0, -13 if py >= 0 else 7), ha='center', fontsize=8, fontweight='bold', color="#15803d")
        ax.annotate(s_lbl, (0, py), textcoords="offset points", xytext=(-8 if px >= 0 else 8, 0), ha='right' if px >= 0 else 'left', va='center', fontsize=8, fontweight='bold', color="#b91c1c")
    else:
        ar, br, ad, bd = params
        for r_val, d_val, col in [(ar, ad, "#2563eb"), (br, bd, "#16a34a")]:
            px, py = math.cos(r_val), math.sin(r_val)
            ax.plot([0, px], [0, py], color=col, lw=2, label=f"{d_val:g}°")


# Часть 13б: Завершение отрисовки двух углов и волн
            ax.scatter([px], [py], color=col, s=55, zorder=6)
            ax.annotate(f"({px:.2f}; {py:.2f})", (px, py), textcoords="offset points", xytext=(6, 6), fontsize=8, fontweight='bold', color=col)

    ax.set_xlim(-1.45, 1.45)
    ax.set_ylim(-1.45, 1.45)
    ax.set_aspect("equal")
    ax.grid(True, ls=":")
    ax.set_title("Единичная окружность", fontsize=11, fontweight="bold")
    ax.legend(loc="upper right", fontsize=8, framealpha=0.95)
    canvas.draw()


def draw_other_plots(mode, params, roots, title_str):
    if mode in ("unit_circle", "two_angles"):
        return draw_circle_points(mode, params)

    if mode in ("trig_wave", "trig_eq"):
        xs = np.linspace(-2 * np.pi, 2 * np.pi, 500)
        if mode == "trig_wave":
            amp, w, fn = params
            ys = amp * (np.sin(w * xs) if fn == "sin" else (np.cos(w * xs) if fn == "cos" else np.tan(w * xs)))
        else:
            fn, val = params
            ys = np.sin(xs) if fn == "sin" else (np.cos(xs) if fn == "cos" else np.tan(xs))
            ax.axhline(val, color="#dc2626", ls="--", lw=1.5, label=f"y = {val:g}")
        ys[np.abs(ys) > 8] = np.nan
        ax.plot(xs, ys, color="#2563eb", lw=2, label=title_str)
        ax.axhline(0, color="black", lw=1)
        ax.axvline(0, color="black", lw=1)
        return canvas.draw()



# Часть 14: Восстановленные точки пересечения, вершина и оси по центру
    key_x = [0] + roots + ([-params[1] / (2 * params[0])] if mode == "quadratic" else [])
    key_y = [0] + ([params[1]] if mode != "quadratic" else [params[2], params[0]*(-params[1]/(2*params[0]))**2 + params[1]*(-params[1]/(2*params[0])) + params[2]])
    x_min, x_max = math.floor(min(key_x)) - 2, math.ceil(max(key_x)) + 2
    y_min, y_max = math.floor(min(key_y)) - 2, math.ceil(max(key_y)) + 2
    step = 1 if max(x_max - x_min, y_max - y_min) <= 16 else 2

    ax.spines['left'].set_position('zero')
    ax.spines['bottom'].set_position('zero')
    ax.spines['right'].set_color('none')
    ax.spines['top'].set_color('none')
    ax.plot(1, 0, ">k", transform=ax.get_yaxis_transform(), clip_on=False)
    ax.plot(0, 1, "^k", transform=ax.get_xaxis_transform(), clip_on=False)
    ax.xaxis.set_major_locator(MultipleLocator(step))
    ax.yaxis.set_major_locator(MultipleLocator(step))
    ax.grid(True, color='#cbd5e1', lw=0.8)
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)

    if mode == "quadratic":
        a, b, c = params
        xs = np.linspace(x_min, x_max, 400)
        ax.plot(xs, a * xs**2 + b * xs + c, color="#2563eb", lw=2, label=f"y = {title_str}")
        xv = -b / (2 * a)
        yv = a * xv**2 + b * xv + c
        ax.plot([xv, xv], [0, yv], color="#16a34a", ls=":", lw=1.2)
        ax.plot([0, xv], [yv, yv], color="#16a34a", ls=":", lw=1.2)
        ax.scatter([xv], [yv], color="#16a34a", s=50, zorder=6, label=f"Вершина ({xv:g}; {yv:g})")
        ax.annotate(f"({xv:g}; {yv:g})", (xv, yv), textcoords="offset points", xytext=(0, -14 if a > 0 else 8), ha='center', fontsize=8, fontweight='bold', color="#15803d")
        ax.scatter([0], [c], color="#9333ea", s=50, zorder=6, label=f"Ось Y: (0; {c:g})")
        ax.annotate(f"(0; {c:g})", (0, c), textcoords="offset points", xytext=(8, 4), ha='left', fontsize=8, fontweight='bold', color="#7e22ce")

# Часть 15: Подписи корней на оси X и настройка меню
    elif mode == "linear":
        k, b = params
        xs = np.linspace(x_min, x_max, 200)
        ax.plot(xs, k * xs + b, color="#2563eb", lw=2, label=f"y = {title_str}")
        ax.scatter([0], [b], color="#9333ea", s=50, zorder=6, label=f"Ось Y: (0; {b:g})")
        ax.annotate(f"(0; {b:g})", (0, b), textcoords="offset points", xytext=(8, 4), ha='left', fontsize=8, fontweight='bold', color="#7e22ce")
    elif mode == "hyperbola":
        k, b = params
        xs1, xs2 = np.linspace(x_min, -0.05, 200), np.linspace(0.05, x_max, 200)
        ax.plot(xs1, k / xs1 + b, color="#2563eb", lw=2, label=f"y = {title_str}")
        ax.plot(xs2, k / xs2 + b, color="#2563eb", lw=2)

    if roots:
        ax.scatter(roots, [0] * len(roots), color="#dc2626", s=55, zorder=7, label="Корни (ось X)")
        for r in roots:
            ax.annotate(f"({r:g}; 0)", (r, 0), textcoords="offset points", xytext=(0, 8), ha='center', fontsize=8.5, fontweight='bold', color="#b91c1c")
    ax.set_title(f"График y = {title_str}", fontsize=11, fontweight="bold")
    ax.legend(loc="upper right", fontsize=8)
    canvas.draw()


SECTIONS = {
    "Уравнения": ["Квадратное (ax² + bx + c = 0)", "Линейное (kx + b = 0)", "Гипербола (k/x + b = 0)"],
    "Матан (анализ)": ["Неопределенный интеграл", "Определенный интеграл", "Производная и Дифференциал", "Предел функции (lim)", "Сумма ряда (Σ)"],
    "Тригонометрия": ["Формулы по углу α", "Сложение и разность (α ± β)", "Триг. уравнения (sin x = a...)", "График волны (sin / cos / tg)"],
    "Прогрессии": ["Арифметическая прогрессия", "Геометрическая прогрессия"]
}


def on_section_change(event=None):

# Часть 16: Динамическое построение полей ввода
    items = SECTIONS[sec_var.get()]
    sub_menu["values"] = items
    sub_var.set(items[0])
    build_inputs()


def build_inputs(event=None):
    for w in inputs_container.winfo_children():
        w.destroy()
    entries.clear()
    sub, f_in = sub_var.get(), ("Segoe UI", 11)
    if sub == "Неопределенный интеграл":
        tk.Label(inputs_container, text="∫ (", font=f_in, bg="#f4f4f9").pack(side=tk.LEFT)
        add_fields([("expr", ") d", 18)], f_in)
        dv_cb = ttk.Combobox(inputs_container, values=["x", "y"], width=3, state="readonly", font=f_in)
        dv_cb.set("x")
        dv_cb.pack(side=tk.LEFT)
        entries["dvar"] = dv_cb
    elif sub == "Определенный интеграл":
        add_fields([("expr", "f(x),", 12), ("a", "от a,", 4), ("b", "до b", 4)], f_in)
    elif sub == "Производная и Дифференциал":
        add_fields([("expr", "f(x),", 12), ("x0", "= x₀", 5)], f_in)
    elif sub == "Предел функции (lim)":
        add_fields([("expr", "f(x),", 12), ("pt", "x →", 5)], f_in)
    elif sub == "Сумма ряда (Σ)":
        add_fields([("expr", "a_k,", 10), ("m", "k от,", 4), ("n", "до n", 4)], f_in)
    else:
        build_other_inputs(sub, f_in)



# Часть 17: Завершение полей ввода и запуск главного окна
def add_fields(spec, f_in):
    for name, lbl, w in spec:
        ent = tk.Entry(inputs_container, width=w, font=f_in, justify="center")
        ent.pack(side=tk.LEFT)
        entries[name] = ent
        tk.Label(inputs_container, text=lbl, font=f_in, bg="#f4f4f9").pack(side=tk.LEFT, padx=(2, 4))


def build_other_inputs(sub, f_in):
    if sub == "Квадратное (ax² + bx + c = 0)":
        add_fields([("a", "x² +", 5), ("b", "x +", 5), ("c", "= 0", 5)], f_in)
    elif sub == "Линейное (kx + b = 0)":
        add_fields([("k", "x +", 5), ("b", "= 0", 5)], f_in)
    elif sub == "Гипербола (k/x + b = 0)":
        add_fields([("k", "/ x +", 5), ("b", "= 0", 5)], f_in)
    elif sub in ("Формулы по углу α", "Сложение и разность (α ± β)"):
        u_cb = ttk.Combobox(inputs_container, values=["град", "рад"], width=5, state="readonly", font=f_in)
        u_cb.set("град")
        u_cb.pack(side=tk.RIGHT, padx=4)
        entries["unit"] = u_cb
        add_fields([("deg", "α", 7)] if "углу" in sub else [("a_deg", "α,", 6), ("b_deg", "β", 6)], f_in)
    elif sub in ("Триг. уравнения (sin x = a...)", "График волны (sin / cos / tg)"):
        cb = ttk.Combobox(inputs_container, values=["sin", "cos", "tg", "ctg"], width=4, state="readonly", font=f_in)
        cb.set("sin")
        cb.pack(side=tk.LEFT, padx=3)
        entries["fn"] = cb
        add_fields([("val", "= a", 5)] if "уравнения" in sub else [("amp", "· A,", 4), ("w", "· ω", 4)], f_in)
    elif sub == "Арифметическая прогрессия":
        add_fields([("a1", "= a₁,", 5), ("d", "= d,", 5), ("n", "= n", 5)], f_in)
    elif sub == "Геометрическая прогрессия":
        add_fields([("b1", "= b₁,", 5), ("q", "= q,", 5), ("n", "= n", 5)], f_in)

root = tk.Tk()
root.title("Универсальный решатель: Алгебра, Тригонометрия и Матан")
root.geometry("1240x650")
root.configure(padx=12, pady=12, bg="#f4f4f9")
top_frame = tk.Frame(root, bg="#f4f4f9")
top_frame.pack(pady=(0, 10), fill=tk.X)
sec_var = tk.StringVar(value="Уравнения")
sec_menu = ttk.Combobox(top_frame, textvariable=sec_var, values=list(SECTIONS.keys()), state="readonly", width=16, font=("Segoe UI", 10, "bold"))
sec_menu.pack(side=tk.LEFT, padx=(0, 6))
sec_menu.bind("<<ComboboxSelected>>", on_section_change)
sub_var = tk.StringVar()
sub_menu = ttk.Combobox(top_frame, textvariable=sub_var, state="readonly", width=28, font=("Segoe UI", 10))
sub_menu.pack(side=tk.LEFT, padx=(0, 12))
sub_menu.bind("<<ComboboxSelected>>", build_inputs)
entries = {}
inputs_container = tk.Frame(top_frame, bg="#f4f4f9")
inputs_container.pack(side=tk.LEFT)
on_section_change()
tk.Button(top_frame, text="Решить", font=("Segoe UI", 10, "bold"), bg="#4a90e2", fg="white", padx=12, pady=3, border=0, command=solve_current).pack(side=tk.LEFT, padx=6)
tk.Button(top_frame, text="Копировать", font=("Segoe UI", 10), bg="#e2e8f0", padx=10, pady=3, border=0, command=copy_solution).pack(side=tk.LEFT)
main_frame = tk.Frame(root, bg="#f4f4f9")
main_frame.pack(fill=tk.BOTH, expand=True)
paper_canvas = tk.Canvas(main_frame, bg="#ffffff", width=500, relief=tk.SOLID, borderwidth=1)
paper_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
paper_canvas.bind("<Configure>", lambda e: draw_grid_paper(paper_canvas, e.width, e.height))
plot_frame = tk.Frame(main_frame, bg="white", relief=tk.SOLID, borderwidth=1)
plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
fig = Figure(figsize=(5.5, 4.5), dpi=100)
ax = fig.add_subplot(111)
canvas = FigureCanvasTkAgg(fig, master=plot_frame)
canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
root.mainloop()

