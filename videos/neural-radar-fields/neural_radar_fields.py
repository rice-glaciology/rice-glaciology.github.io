"""
Neural Radar Fields: an explainer video in the 3Blue1Brown style (Manim Community).

Companion to: A. Hoffman & J. Paden, "Mapping 3D englacial structure using
Neural Radiance Fields" (draft).

Render everything (1080p30) and stitch with:
    ./render.sh
or a single scene:
    manim -qh neural_radar_fields.py S04Ghost
"""
import numpy as np
from manim import *

FONT = "Inter"
ICE = "#9CDCEB"
ICE_FILL = "#1C3D52"
BED = "#C08552"
FIELD = RED_C          # the neural field's bed
MUSIC_C = BLUE_C       # MUSIC
MVDR_C = GREEN_C       # MVDR
config.background_color = "#0B0E14"


def T(s, size=30, color=WHITE, **kw):
    return Text(s, font=FONT, font_size=size, color=color, **kw)


class Base(Scene):
    """Adds a bottom caption track, like narrated subtitles."""

    caption = None

    def cap(self, s, wait=None, size=26):
        new = T(s, size=size, color=GREY_A).to_edge(DOWN, buff=0.35)
        if new.width > 13:
            new.scale_to_fit_width(13)
        if self.caption is None:
            self.play(FadeIn(new, shift=0.15 * UP), run_time=0.6)
        else:
            self.play(FadeOut(self.caption, shift=0.15 * UP),
                      FadeIn(new, shift=0.15 * UP), run_time=0.6)
        self.caption = new
        if wait:
            self.wait(wait)

    def clear_all(self, run_time=0.8):
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=run_time)
        self.caption = None


def bed_profile(x, seed=0):
    rng = np.random.default_rng(seed)
    y = -2.2 + 0.35 * np.cos(0.6 * x)
    for k in range(1, 9):
        y += rng.normal() * 0.18 / k ** 0.9 * np.sin(k * 1.3 * x + rng.uniform(0, 6))
    return y


def airplane(scale=0.5, color=GREY_B):
    body = Polygon([-1.2, 0, 0], [1.2, 0.08, 0], [1.4, 0, 0], [1.2, -0.08, 0],
                   color=color, fill_opacity=1, stroke_width=0)
    wing = Polygon([-0.1, 0, 0], [0.35, 0, 0], [-0.35, 0.9, 0], [-0.55, 0.9, 0],
                   color=color, fill_opacity=1, stroke_width=0)
    wing2 = wing.copy().flip(RIGHT)
    tail = Polygon([-1.2, 0, 0], [-0.9, 0, 0], [-1.25, 0.45, 0], [-1.4, 0.45, 0],
                   color=color, fill_opacity=1, stroke_width=0)
    return VGroup(wing, wing2, body, tail).scale(scale)


# --------------------------------------------------------------------------
class S01Title(Base):
    def construct(self):
        title = T("Neural Radar Fields", 64)
        sub = T("Mapping the bed beneath an ice sheet in 3-D", 30, GREY_B)
        sub.next_to(title, DOWN, buff=0.35)
        who = T("Andrew Hoffman  &  John Paden", 24, GREY_C).next_to(sub, DOWN, buff=0.6)
        self.play(Write(title), run_time=1.5)
        self.play(FadeIn(sub, shift=0.2 * UP), FadeIn(who), run_time=1)
        self.wait(1.5)
        self.play(FadeOut(VGroup(title, sub, who)))

        # Ice sheet cross-section
        xs = np.linspace(-7.5, 7.5, 300)
        surf_y = 1.6 + 0.15 * np.cos(0.25 * xs)
        bed_y = bed_profile(xs)
        ice = Polygon(*[[x, y, 0] for x, y in zip(xs, surf_y)],
                      *[[x, y, 0] for x, y in zip(xs[::-1], bed_y[::-1])],
                      stroke_width=0, fill_color=ICE_FILL, fill_opacity=0.9)
        surf = VMobject(color=ICE, stroke_width=3).set_points_smoothly(
            [[x, y, 0] for x, y in zip(xs[::6], surf_y[::6])])
        bed = VMobject(color=BED, stroke_width=4).set_points_smoothly(
            [[x, y, 0] for x, y in zip(xs[::3], bed_y[::3])])
        rock = Polygon(*[[x, y, 0] for x, y in zip(xs, bed_y)], [7.5, -3.4, 0], [-7.5, -3.4, 0],
                       stroke_width=0, fill_color="#3A2A1E", fill_opacity=1)
        lab_ice = T("ice  (2–3 km thick)", 24, ICE).move_to([-4.2, 0.3, 0])
        lab_bed = T("bed", 24, BED).move_to([4.8, -1.4, 0])

        self.play(FadeIn(ice), Create(surf), run_time=1.2)
        self.cap("Ice-flow models that project sea-level rise start from one hidden surface:")
        self.play(FadeIn(rock), Create(bed), FadeIn(lab_ice), run_time=1.5)
        self.play(Write(lab_bed))
        self.cap("the bed — the rock beneath kilometres of ice.", wait=1.5)

        plane = airplane().move_to([-8, 3, 0])
        self.add(plane)
        self.play(plane.animate.move_to([0, 3, 0]), run_time=1.5, rate_func=smooth)
        beam = DashedLine(plane.get_bottom(), [0, bed_profile(np.array([0.0]))[0], 0],
                          color=YELLOW, dash_length=0.12)
        self.play(Create(beam))
        self.cap("A radar sounder sees the bed directly beneath the aircraft —", wait=1)
        line_pts = [[x, bed_profile(np.array([x]))[0], 0] for x in np.linspace(-0.08, 0.08, 3)]
        dot = Dot(line_pts[1], color=YELLOW)
        self.play(FadeIn(dot, scale=2))
        self.cap("one line of bed per flight line, with gaps of kilometres in between.", wait=2)
        self.cap("A swath radar instead maps a strip kilometres wide in one pass.", wait=0.5)

        angs = np.linspace(-35, 35, 15)
        rays = VGroup()
        for a in angs:
            xb = 3 * 2 * np.tan(np.deg2rad(a))
            rays.add(Line(plane.get_bottom(), [xb, bed_profile(np.array([xb]))[0], 0],
                          stroke_width=2, color=YELLOW, stroke_opacity=0.6))
        swath = bed.copy().set_color(YELLOW).set_stroke(width=7)
        swath_pts = [[x, bed_profile(np.array([x]))[0], 0] for x in np.linspace(-4.2, 4.2, 80)]
        swath = VMobject(color=YELLOW, stroke_width=7).set_points_smoothly(swath_pts)
        self.play(FadeOut(beam), FadeOut(dot), LaggedStartMap(Create, rays, lag_ratio=0.05), run_time=1.5)
        self.play(Create(swath), run_time=1.5)
        self.wait(1)
        self.cap("The hard part: knowing which direction each echo came from.", wait=2)
        self.clear_all()


# --------------------------------------------------------------------------
class S02Array(Base):
    def construct(self):
        # Equal-range ambiguity
        plane = airplane().move_to([0, 3, 0])
        xs = np.linspace(-7, 7, 300)
        bed = VMobject(color=BED, stroke_width=4).set_points_smoothly(
            [[x, -1.2 + 0.25 * np.cos(0.7 * x), 0] for x in xs[::4]])
        self.add(plane, bed)
        self.cap("Echoes that travel the same distance arrive at the same time.")
        r = 4.6
        arc = Arc(radius=r, start_angle=-PI / 2 - 0.85, angle=1.7, arc_center=plane.get_center(),
                  color=TEAL, stroke_width=3)
        self.play(Create(arc), run_time=1.5)

        def hit(sign):
            # intersect circle with bed numerically
            best = None
            for x in np.linspace(0, 4.5, 2000) * sign:
                y = -1.2 + 0.25 * np.cos(0.7 * x)
                d = abs(np.hypot(x - 0, y - 3) - r)
                if best is None or d < best[0]:
                    best = (d, x, y)
            return np.array([best[1], best[2], 0])

        pL, pR = hit(-1), hit(1)
        dL, dR = Dot(pL, color=YELLOW), Dot(pR, color=YELLOW)
        lL = Line(plane.get_center(), pL, color=YELLOW)
        lR = Line(plane.get_center(), pR, color=YELLOW)
        self.play(FadeIn(dL, scale=2), FadeIn(dR, scale=2), Create(lL), Create(lR))
        self.cap("Left or right?  One antenna cannot tell — so we use many.", wait=2)
        self.clear_all()

        # Array + tilted plane wave
        N = 7
        d = 1.3
        elems = VGroup(*[Square(0.32, color=GREY_B, fill_opacity=1, fill_color=GREY_D)
                         .move_to([(i - (N - 1) / 2) * d, -2.0, 0]) for i in range(N)])
        lab = T("receive array", 24, GREY_B).next_to(elems, DOWN, buff=0.3)
        self.play(LaggedStartMap(FadeIn, elems, lag_ratio=0.1), FadeIn(lab))
        self.cap("A wave arriving at angle θ reaches each antenna a little later than the last.")

        theta = ValueTracker(25 * DEGREES)

        def fronts():
            th = theta.get_value()
            n = np.array([np.sin(th), np.cos(th), 0])   # propagation is -n
            t = np.array([np.cos(th), -np.sin(th), 0])
            g = VGroup()
            for k in range(5):
                c = np.array([0, -2.0, 0]) + n * (1.0 + 1.0 * k)
                g.add(Line(c - 5.5 * t, c + 5.5 * t, color=YELLOW, stroke_width=3,
                           stroke_opacity=1 - 0.15 * k))
            return g

        wf = always_redraw(fronts)
        arrow = always_redraw(lambda: Arrow(
            np.array([0, -2, 0]) + 4.4 * np.array([np.sin(theta.get_value()), np.cos(theta.get_value()), 0]),
            np.array([0, -2, 0]) + 3.0 * np.array([np.sin(theta.get_value()), np.cos(theta.get_value()), 0]),
            color=YELLOW, buff=0))
        self.play(Create(wf), GrowArrow(arrow), run_time=1.5)

        # path difference between two adjacent elements
        def pathdiff():
            th = theta.get_value()
            p0 = elems[3].get_center()
            p1 = elems[4].get_center()
            n = np.array([np.sin(th), np.cos(th), 0])
            t = np.array([np.cos(th), -np.sin(th), 0])
            front = DashedLine(p1 - 1.6 * t, p1 + 1.6 * t, color=WHITE, stroke_width=2)
            seg = Line(p0, p0 + n * np.dot(p1 - p0, n), color=RED_C, stroke_width=8)
            return VGroup(front, seg)

        pd = always_redraw(pathdiff)
        pd_lab = MathTex(r"d\sin\theta", color=RED_C).move_to(elems[3].get_center() + np.array([-0.9, 0.9, 0]))
        self.play(Create(pd), Write(pd_lab))
        self.cap("The extra path, d sin θ, becomes a phase step from one antenna to the next.", wait=1)
        self.play(theta.animate.set_value(-20 * DEGREES), run_time=2.5)
        self.play(theta.animate.set_value(10 * DEGREES), run_time=1.5)

        eq = MathTex(r"\mathbf{a}(\theta)=\big[\,1,\;e^{i\phi},\;e^{2i\phi},\;\dots\big],\qquad",
                     r"\phi=\frac{4\pi d\sin\theta}{\lambda}").scale(0.9).to_edge(UP, buff=0.5)
        self.play(Write(eq), run_time=2)
        self.cap("That pattern of phases is the steering vector a(θ): the array's fingerprint of a direction.",
                 wait=2.5)
        self.clear_all()


# --------------------------------------------------------------------------
def doa_image(n_ang=96, n_t=56, ghost=0.0, seed=2):
    """Synthetic direction-of-arrival image: bed arc bright near nadir, fading off nadir."""
    rng = np.random.default_rng(seed)
    ang = np.linspace(-60, 60, n_ang)
    t = np.linspace(0, 1, n_t)
    arc = 0.12 + 0.75 * (1 / np.cos(np.deg2rad(ang)) - 1) / (1 / np.cos(np.deg2rad(60)) - 1)
    amp = np.exp(-(ang / 22) ** 2) * 1.0 + 0.05
    img = rng.random((n_t, n_ang)) * 0.22
    for j in range(n_ang):
        img[:, j] += amp[j] * np.exp(-((t - arc[j]) / 0.025) ** 2)
    if ghost:
        shift = 30
        for j in range(n_ang):
            src = j + shift
            if 0 <= src < n_ang:
                img[:, j] += ghost * amp[src] * 3 * np.exp(-((t - arc[src]) / 0.025) ** 2) * (ang[j] < -10)
    return ang, t, arc, np.clip(img, 0, 1)


def image_mob(img, width=7.0, height=4.0, cmap=None):
    n_t, n_a = img.shape
    cw, ch = width / n_a, height / n_t
    g = VGroup()
    for i in range(n_t):
        for j in range(n_a):
            v = img[i, j]
            g.add(Rectangle(width=cw, height=ch, stroke_width=0,
                            fill_color=interpolate_color(BLACK, WHITE, v), fill_opacity=1)
                  .move_to([(j + 0.5) * cw - width / 2, height / 2 - (i + 0.5) * ch, 0]))
    return g


class S03Pipeline(Base):
    def construct(self):
        W, H = 7.0, 4.0
        ang, t, arc, img = doa_image()
        im = image_mob(img, W, H).shift(0.4 * UP)
        frame = Rectangle(width=W, height=H, color=GREY_B, stroke_width=2).move_to(im)
        xl = T("direction of arrival", 22, GREY_B).next_to(frame, DOWN, buff=0.15)
        yl = T("two-way time", 22, GREY_B).rotate(PI / 2).next_to(frame, LEFT, buff=0.15)
        ticks = VGroup(*[T(f"{a}°", 18, GREY_C).move_to(frame.get_corner(DL) + RIGHT * W * (a + 60) / 120 + 0.18 * UP + 0.0 * DOWN)
                         for a in (-60, 0, 60)])
        for tk in ticks:
            tk.shift(0.35 * DOWN)
        xl.next_to(ticks, DOWN, buff=0.08)
        self.cap("For every range bin, a beamformer scans all directions at once.")
        self.play(FadeIn(im, lag_ratio=0.002), Create(frame), FadeIn(xl), FadeIn(yl), FadeIn(ticks), run_time=2.5)
        self.cap("MUSIC or MVDR turn the echoes into an image: time down, direction across.", wait=1.5)

        def to_xy(a, tt):
            return frame.get_corner(UL) + RIGHT * W * (a + 60) / 120 + DOWN * H * tt

        self.cap("The bed is the bright arc: nearest at nadir, farther off to each side.", wait=1)
        true_arc = VMobject(color=YELLOW, stroke_width=3).set_points_smoothly(
            [to_xy(a, tt) for a, tt in zip(ang[::3], arc[::3])])
        self.play(Create(true_arc), run_time=1.5)
        self.play(true_arc.animate.set_stroke(opacity=0.25))

        # tracker: follows near nadir, wanders off nadir
        rng = np.random.default_rng(5)
        trk = arc.copy()
        off = np.abs(ang) > 25
        drift = np.cumsum(rng.normal(0, 0.012, len(ang)))
        trk[off] = arc[off] - 0.08 * (np.abs(ang[off]) - 25) / 35 + drift[off] - drift[off].mean()
        tracker = VMobject(color=MUSIC_C, stroke_width=4).set_points_smoothly(
            [to_xy(a, tt) for a, tt in zip(ang[::2], trk[::2])])
        tag = T("tracked bed", 22, MUSIC_C).next_to(frame, RIGHT, buff=0.2).shift(UP)
        self.cap("A tracker then threads a surface through the image, line after line.")
        self.play(Create(tracker), FadeIn(tag), run_time=2.5)
        self.wait(0.5)
        self.cap("Off nadir the echo fades — but an estimator and tracker return some direction regardless.",
                 wait=1)
        zone = VGroup(
            Rectangle(width=W * 35 / 120, height=H, stroke_width=0, fill_color=RED, fill_opacity=0.18)
            .align_to(frame, LEFT).align_to(frame, UP),
            Rectangle(width=W * 35 / 120, height=H, stroke_width=0, fill_color=RED, fill_opacity=0.18)
            .align_to(frame, RIGHT).align_to(frame, UP))
        q = T("?", 60, RED_C)
        qs = VGroup(q.copy().move_to(zone[0]), q.copy().move_to(zone[1]))
        self.play(FadeIn(zone), Write(qs))
        self.cap("Where the bed is weak, the surface follows artifacts — and nothing flags it.", wait=2.5)
        self.clear_all()


# --------------------------------------------------------------------------
class S04Ghost(Base):
    def construct(self):
        title = T("The array's ghost", 40).to_edge(UP, buff=0.4)
        self.play(Write(title))

        N = 16
        elems = VGroup()
        signs = VGroup()
        for i in range(N):
            s = Square(0.3, color=GREY_B, fill_opacity=1, fill_color=GREY_D).move_to([(i - 7.5) * 0.55, 2.2, 0])
            elems.add(s)
            sg = MathTex("+" if i % 2 == 0 else "-", color=ORANGE if i % 2 == 0 else PURPLE_B).scale(0.7)
            sg.next_to(s, DOWN, buff=0.12)
            signs.add(sg)
        self.play(LaggedStartMap(FadeIn, elems, lag_ratio=0.05))
        self.cap("Real arrays are not perfect. Alternate elements see the echo slightly differently.")
        self.play(LaggedStartMap(FadeIn, signs, lag_ratio=0.05))
        eq = MathTex(r"\mathbf{a}(\theta)\,e^{\,s\,z(\theta)/2},\qquad s=\pm1").next_to(signs, DOWN, buff=0.3)
        self.play(Write(eq))
        self.cap("That small error alternates along the array: + − + − …", wait=1.5)

        # Beam pattern: true echo at u0, ghost lambda/4d away in sin(theta)
        lam, d = 0.42, 0.117
        u0 = np.sin(np.deg2rad(36))
        n = np.arange(N)

        def a(u):
            return np.exp(1j * 4 * np.pi * n * d * u / lam)

        def pattern(z):
            sgn = np.where(n % 2 == 0, 1, -1)
            x = a(u0) * np.exp(sgn * z / 2)
            us = np.linspace(-1, 1, 801)
            p = np.array([np.abs(np.vdot(a(u), x)) ** 2 for u in us])
            p = 10 * np.log10(p / p.max() + 1e-6)
            return us, np.clip(p, -40, 0)

        ax = Axes(x_range=[-1, 1, 0.5], y_range=[0, 40, 10], x_length=10, y_length=2.6,
                  axis_config={"color": GREY_B, "include_tip": False}).shift(0.65 * DOWN)
        xlab = T("sin(direction of arrival)", 20, GREY_B).next_to(ax, DOWN, buff=0.1)
        ylab = T("beam power, dB", 20, GREY_B).rotate(PI / 2).next_to(ax, LEFT, buff=0.1)
        self.play(FadeOut(eq), Create(ax), FadeIn(xlab), FadeIn(ylab))

        zt = ValueTracker(0.0)

        def curve():
            us, p = pattern(zt.get_value() * (0.55 + 0.7j))
            return ax.plot_line_graph(us, p + 40, add_vertex_dots=False, line_color=YELLOW, stroke_width=3)

        c = always_redraw(curve)
        self.add(c)
        true_lab = T("true echo", 20, YELLOW).next_to(ax.c2p(u0, 40), UP, buff=0.1)
        self.play(FadeIn(true_lab))
        self.cap("With a perfect array, one echo gives one peak.", wait=1)
        self.play(zt.animate.set_value(1.0), run_time=3)
        ug = u0 - lam / (4 * d)
        ghost_lab = T("ghost", 20, RED_C).next_to(ax.c2p(ug, 30), UP, buff=0.2)
        brace = BraceBetweenPoints(ax.c2p(ug, -1), ax.c2p(u0, -1), DOWN, color=RED_C)
        blab = MathTex(r"\lambda/4d", color=RED_C).next_to(brace, DOWN, buff=0.05).scale(0.8)
        self.play(FadeIn(ghost_lab), FadeOut(xlab), GrowFromCenter(brace), Write(blab))
        self.cap("With the alternating error, every echo grows a copy exactly λ/4d away in sin θ.", wait=1.5)
        pw = MathTex(r"\text{ghost power}=\left|\tanh\!\left(z/2\right)\right|^2", color=RED_C).scale(0.8)
        pw.move_to(ax.c2p(-0.62, 46))
        self.play(Write(pw))
        self.cap("At White Island, the bright ice-surface echo's ghost lands right on the bed.", wait=2)
        self.cap("MUSIC and MVDR, built with the production steering vectors, carry the ghost too.", wait=2)
        self.cap("Lesson one: check the array on the nadir echo before doing tomography.", wait=2.5)
        self.clear_all()


# --------------------------------------------------------------------------
class S05NeuralField(Base):
    def construct(self):
        title = T("Instead: fit the bed itself", 40).to_edge(UP, buff=0.4)
        self.play(Write(title))
        self.cap("Rather than estimate a direction in every bin, we describe the whole bed as a function.")

        # Coarse-to-fine Fourier features on a profile
        ax = Axes(x_range=[-6, 6, 2], y_range=[-1.5, 1.5, 1], x_length=10, y_length=3,
                  axis_config={"color": GREY_D, "include_tip": False}).shift(0.2 * DOWN)
        xs = np.linspace(-6, 6, 400)
        rng = np.random.default_rng(3)
        comps = [(k, rng.normal() * 0.7 / k ** 0.9, rng.uniform(0, 6)) for k in range(1, 15)]

        def h(K):
            y = np.zeros_like(xs)
            for k, A, ph in comps[:K]:
                y += A * np.sin(0.45 * k * xs + ph)
            return y

        truth = ax.plot_line_graph(xs, h(14), add_vertex_dots=False, line_color=GREY_C, stroke_width=2)
        truth.set_stroke(opacity=0.5)
        hx = MathTex(r"h(x,y)", color=FIELD).to_corner(UL, buff=0.9).shift(0.6 * DOWN)
        self.play(Create(ax), FadeIn(truth))
        Kt = ValueTracker(1)
        prof = always_redraw(lambda: ax.plot_line_graph(
            xs, h(int(Kt.get_value())), add_vertex_dots=False, line_color=FIELD, stroke_width=4))
        lab = always_redraw(lambda: T(f"Fourier features: {int(Kt.get_value())} band" +
                                      ("s" if int(Kt.get_value()) > 1 else ""), 22, GREY_A)
                            .to_corner(UR, buff=0.9).shift(0.6 * DOWN))
        self.add(prof, lab)
        self.play(Write(hx))
        self.cap("Bed height = the 2-D nadir pick plus a network of Fourier features…")
        self.play(Kt.animate.set_value(14), run_time=5, rate_func=linear)
        self.cap("…introduced coarse to fine, so the broad shape settles before the roughness.", wait=1.5)
        self.clear_all()

        # Pipeline diagram
        def box(s, color, w=2.4):
            r = RoundedRectangle(corner_radius=0.15, width=w, height=1.1, color=color)
            txt = Tex(s).scale(0.6)
            if txt.width > w - 0.2:
                txt.scale_to_fit_width(w - 0.2)
            return VGroup(r, txt.move_to(r))

        b1 = box(r"$(x,y)$", GREY_B, 1.6)
        b2 = box(r"Fourier\\features $\gamma(x,y)$", TEAL)
        b3 = box(r"neural\\network", PURPLE_B, 2.0)
        b4 = box(r"bed height $h$\\reflectivity $\rho$", FIELD)
        b5 = box(r"physical\\forward model", YELLOW, 2.6)
        row = VGroup(b1, b2, b3, b4).arrange(RIGHT, buff=0.5).shift(1.6 * UP)
        b5.next_to(b4, DOWN, buff=1.0)
        b6 = box(r"modelled covariance\\$\mathbf{R}_{\mathrm{model}}$ per range bin", YELLOW, 3.2)
        b7 = box(r"measured snapshots\\$\mathbf{R}_{\mathrm{data}}$", GREY_B, 3.0)
        b6.next_to(b5, LEFT, buff=0.9)
        b7.next_to(b6, LEFT, buff=0.9)
        arrows = VGroup(*[Arrow(a.get_right(), b.get_left(), buff=0.08, color=GREY_B)
                          for a, b in [(b1, b2), (b2, b3), (b3, b4)]],
                        Arrow(b4.get_bottom(), b5.get_top(), buff=0.08, color=GREY_B),
                        Arrow(b5.get_left(), b6.get_right(), buff=0.08, color=GREY_B))
        cmp = DoubleArrow(b7.get_right(), b6.get_left(), buff=0.08, color=WHITE)
        for m, a in zip([b2, b3, b4], arrows[:3]):
            pass
        self.play(FadeIn(b1))
        for m, a in zip([b2, b3, b4], arrows[:3]):
            self.play(GrowArrow(a), FadeIn(m, shift=0.2 * RIGHT), run_time=0.7)
        self.cap("A small network maps every map position to bed height and reflectivity.", wait=1)
        self.play(GrowArrow(arrows[3]), FadeIn(b5))
        details = VGroup(
            T("• geometry & refraction at the ice surface", 20, GREY_A),
            T("• the array as the data see it: channel gains, steering error", 20, GREY_A),
            T("• other echoes: englacial layers, the ice-surface echo and its tail", 20, GREY_A),
            T("• noise", 20, GREY_A),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12).next_to(b5, RIGHT, buff=0.4).shift(0.1 * DOWN)
        if details.get_right()[0] > 7:
            details.scale_to_fit_width(7 - details.get_left()[0] - 0.1)
        self.cap("A physical model renders that bed, line by line, into what each range bin should hold:")
        self.play(LaggedStartMap(FadeIn, details, lag_ratio=0.3), run_time=2)
        self.wait(1)
        self.play(GrowArrow(arrows[4]), FadeIn(b6))
        self.play(FadeIn(b7), GrowFromCenter(cmp))
        loss = MathTex(r"\mathcal{L}=-\log p(\text{snapshots}\mid h,\rho)\;+\;\text{curvature penalty}",
                       color=WHITE).scale(0.75).next_to(VGroup(b6, b7), DOWN, buff=0.45)
        self.play(Write(loss))
        self.cap("Compare with the measured covariance: the fit maximises the snapshots' likelihood.", wait=1)

        ytop = row.get_top()[1] + 0.45
        xl_ = min(b7.get_left()[0], b1.get_left()[0], loss.get_left()[0]) - 0.4
        back = VGroup(
            VMobject(color=RED_C, stroke_width=4).set_points_as_corners([
                loss.get_left() + 0.1 * LEFT, [xl_, loss.get_center()[1], 0], [xl_, ytop, 0],
                [b3.get_center()[0], ytop, 0]]),
            Arrow([b3.get_center()[0], ytop + 0.02, 0], b3.get_top() + 0.05 * UP, buff=0,
                  color=RED_C, stroke_width=4, max_tip_length_to_length_ratio=0.5))
        back_lab = T("gradients", 22, RED_C).next_to(back.get_corner(UL), DR, buff=0.1).shift(0.05 * UP + 0.4 * RIGHT)
        back_lab.next_to([b2.get_center()[0], ytop, 0], UP, buff=0.08)
        self.play(Create(back), FadeIn(back_lab))
        self.cap("Gradients flow back through the physics into the network — the bed is learned, not tracked.",
                 wait=2.5)
        self.clear_all()


# --------------------------------------------------------------------------
class S06Uncertainty(Base):
    def construct(self):
        title = T("How well does one pass know its error?", 38).to_edge(UP, buff=0.4)
        self.play(Write(title))

        ax = Axes(x_range=[-35, 35, 10], y_range=[-1.6, 1.6, 1], x_length=10.5, y_length=3.2,
                  axis_config={"color": GREY_D, "include_tip": False}).shift(0.5 * UP)
        xl = T("direction of arrival (°)", 20, GREY_B).next_to(ax, DOWN, buff=0.1)
        ang = np.linspace(-35, 35, 300)
        rng = np.random.default_rng(11)
        base = 0.6 * np.sin(ang / 9) + 0.25 * np.cos(ang / 3.1)
        snr_db = 25 - 45 * (np.abs(ang) / 35) ** 2          # strong at nadir, gone off nadir
        sigma = 0.04 * (10 ** (snr_db / 10)) ** -0.5 * 8 + 0.02
        sigma = np.clip(sigma, 0.02, 0.35)
        kern = np.exp(-0.5 * (np.arange(-30, 31) / 9.0) ** 2)
        kern /= np.sqrt((kern ** 2).sum())
        seeds = []
        for s in range(3):
            noise = np.convolve(rng.normal(0, 1, len(ang)), kern, mode="same") * sigma
            seeds.append(base + noise)
        seeds = np.array(seeds)
        cols = [RED_A, RED_C, RED_E]
        self.play(Create(ax), FadeIn(xl))
        self.cap("Run the fit three times from different random seeds.")
        curves = VGroup(*[ax.plot_line_graph(ang, sd, add_vertex_dots=False, line_color=c, stroke_width=2.5)
                          for sd, c in zip(seeds, cols)])
        self.play(LaggedStartMap(Create, curves, lag_ratio=0.4), run_time=3)
        self.cap("Near nadir, where the echo is strong, the seeds agree to a metre or two.", wait=1.5)
        med = np.median(seeds, axis=0)
        spread = seeds.max(0) - seeds.min(0) + 0.04
        band = Polygon(*[ax.c2p(a, m + s) for a, m, s in zip(ang, med, spread)],
                       *[ax.c2p(a, m - s) for a, m, s in zip(ang[::-1], med[::-1], spread[::-1])],
                       stroke_width=0, fill_color=FIELD, fill_opacity=0.3)
        medc = ax.plot_line_graph(ang, med, add_vertex_dots=False, line_color=WHITE, stroke_width=3)
        self.cap("Their median is the bed; their spread is its uncertainty.")
        self.play(FadeIn(band), ReplacementTransform(curves, medc), run_time=2)
        self.wait(1)

        # SNR bar
        ax2 = Axes(x_range=[-35, 35, 10], y_range=[-20, 30, 10], x_length=10.5, y_length=1.6,
                   axis_config={"color": GREY_D, "include_tip": False}).next_to(ax, DOWN, buff=0.6)
        snr = ax2.plot_line_graph(ang, np.clip(snr_db, -20, 30), add_vertex_dots=False,
                                  line_color=YELLOW, stroke_width=3)
        snr_lab = T("echo SNR", 20, YELLOW).next_to(ax2, RIGHT, buff=0.1)
        zero = DashedLine(ax2.c2p(-35, 0), ax2.c2p(35, 0), color=GREY_C)
        self.play(FadeOut(xl), Create(ax2), Create(snr), FadeIn(snr_lab), Create(zero))
        law = MathTex(r"\sigma\;\propto\;\mathrm{SNR}^{-1/2}", color=YELLOW).to_corner(UR, buff=0.6).shift(0.9 * DOWN)
        self.play(Write(law))
        self.cap("The predicted error follows the energy the bed returns: σ ∝ SNR^(−1/2), like Cramér–Rao.",
                 wait=2)
        self.cap("On the 2014 swath it falls from 16 m where the echo is 20 dB under the noise to about 2 m.",
                 wait=2.5)
        self.cap("Where the echo is gone, conditional realisations keep the bed's roughness — their spread is the error bar.",
                 wait=2.5)
        self.clear_all()


# --------------------------------------------------------------------------
class S07Results(Base):
    def bars(self, vals, labels, colors, unit, ymax, title):
        ax = Axes(x_range=[0, len(vals) + 1, 1], y_range=[0, ymax, ymax / 4], x_length=6, y_length=3.6,
                  axis_config={"color": GREY_D, "include_tip": False},
                  x_axis_config={"include_ticks": False})
        g = VGroup()
        for i, (v, l, c) in enumerate(zip(vals, labels, colors)):
            r = Rectangle(width=0.9, height=ax.c2p(0, v)[1] - ax.c2p(0, 0)[1], stroke_width=0,
                          fill_color=c, fill_opacity=0.9)
            r.move_to(ax.c2p(i + 1, 0), aligned_edge=DOWN)
            num = T(f"{v:g} {unit}", 22, c).next_to(r, UP, buff=0.1)
            lab = T(l, 22, c).next_to(ax.c2p(i + 1, 0), DOWN, buff=0.2)
            g.add(VGroup(r, num, lab))
        tt = T(title, 24, GREY_A).next_to(ax, UP, buff=0.4)
        return ax, g, tt

    def construct(self):
        title = T("Does it work?", 42).to_edge(UP, buff=0.4)
        self.play(Write(title))
        self.cap("First, synthetic frames where we know the true bed.")
        syn = VGroup(T("Synthetic frames:", 30, GREY_A),
                     T("within 0.3–0.5 m of the true bed", 34, FIELD),
                     T("wherever the modelled echo is above the noise —", 26, GREY_A),
                     T("and it reports where that is.", 26, GREY_A)).arrange(DOWN, buff=0.25)
        self.play(LaggedStartMap(FadeIn, syn, lag_ratio=0.3), run_time=2)
        self.wait(2.5)
        self.play(FadeOut(syn))

        self.cap("Then real data: a 2019 line crossing the 2014 Greenland swath, with independent picks.")
        ax, g, tt = self.bars([2.4, 5.6, 13.0], ["neural field", "MUSIC", "MVDR"],
                              [FIELD, MUSIC_C, MVDR_C], "m", 14, "RMS error vs. crossing-line picks (echo ≥ 3 dB)")
        VGroup(ax, g, tt).shift(0.3 * DOWN)
        self.play(Create(ax), FadeIn(tt))
        for b in g:
            self.play(GrowFromEdge(b[0], DOWN), FadeIn(b[1]), FadeIn(b[2]), run_time=0.8)
        self.wait(1.5)
        self.cap("Beyond 15° off nadir, MUSIC's bed sits 32–75 m too high and MVDR's 45–163 m:", wait=1)
        self.cap("the trough walls in their maps are artifacts.", wait=2)
        self.play(FadeOut(VGroup(ax, g, tt)))

        # Repeat passes + resolution
        self.cap("Two passes five days apart, flown in opposite directions:")
        rep = VGroup(T("90–96%", 64, FIELD),
                     T("of the field's bed agrees within 10 m", 28, GREY_A),
                     T("out to 20° between the two passes", 28, GREY_A)).arrange(DOWN, buff=0.2).shift(0.4 * UP)
        self.play(FadeIn(rep, shift=0.2 * UP))
        self.wait(2.5)
        self.play(FadeOut(rep))
        self.cap("And the relief that repeats between passes is much finer:")
        ax, g, tt = self.bars([155, 349, 349], ["neural field", "MUSIC", "MVDR"],
                              [FIELD, MUSIC_C, MVDR_C], "m", 400, "Shortest wavelength repeated across track")
        VGroup(ax, g, tt).shift(0.3 * DOWN)
        self.play(Create(ax), FadeIn(tt))
        for b in g:
            self.play(GrowFromEdge(b[0], DOWN), FadeIn(b[1]), FadeIn(b[2]), run_time=0.8)
        self.cap("Shorter is better: the field resolves relief at less than half the wavelength.", wait=2.5)
        self.cap("A caveat it is honest about: repeatability is not accuracy — a bias both passes share cancels.",
                 wait=2.5)
        self.clear_all()


# --------------------------------------------------------------------------
class S08Takeaways(Base):
    def construct(self):
        title = T("Takeaways", 44).to_edge(UP, buff=0.6)
        items = VGroup(
            T("1.  Fit the bed, not a direction per bin: a neural field rendered", 28),
            T("     through the radar's physics uses every echo at once.", 28, GREY_A),
            T("2.  One pass gives its own error bar — and independent data confirm it", 28),
            T("     within 25° of nadir.", 28, GREY_A),
            T("3.  Check the array on the nadir echo first: an uncorrected", 28),
            T("     steering error puts a ghost λ/4d away from every echo.", 28, GREY_A),
            T("4.  Where trackers and the field differ off nadir, the tracked", 28),
            T("     bed follows array artifacts or the surface echo.", 28, GREY_A),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        for k in range(1, len(items), 2):
            items[k].shift(0.45 * RIGHT)
        items.next_to(title, DOWN, buff=0.6).set_x(0)
        self.play(Write(title))
        for i in range(0, len(items), 2):
            self.play(FadeIn(items[i], shift=0.2 * RIGHT), FadeIn(items[i + 1], shift=0.2 * RIGHT), run_time=1)
            self.wait(2.2)
        self.wait(1)
        self.play(FadeOut(VGroup(title, items)))
        nxt = T("Next: englacial structure in 3-D", 40, ICE)
        ref = T("Hoffman & Paden — Mapping 3D englacial structure using Neural Radiance Fields", 22, GREY_B)
        lab = T("Rice Glaciology", 26, GREY_A)
        VGroup(nxt, ref, lab).arrange(DOWN, buff=0.5)
        self.play(Write(nxt))
        self.play(FadeIn(ref), FadeIn(lab))
        self.wait(3)
        self.play(FadeOut(VGroup(nxt, ref, lab)))
