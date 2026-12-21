import streamlit as st
import streamlit.components.v1 as components
import importlib
import importlib.util


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="QuantLab",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# PROFESSIONAL UI STYLING
# ============================================================

st.markdown("""
<style>

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.45rem;
}

[data-testid="stSidebar"] hr {
    margin: 0.7rem 0;
}

.brand {
    font-size: 34px;
    font-weight: 800;
    color: #5eead4;
    letter-spacing: -1px;
}

.brand-sub {
    color: #94a3b8;
    font-size: 12px;
    margin-top: 3px;
    margin-bottom: 12px;
}

.academic-card {
    background: #132336;
    border: 1px solid #30465b;
    border-radius: 12px;
    padding: 14px;
}

.academic-section {
    padding: 9px 0;
    border-bottom: 1px solid #2c3e50;
}

.academic-section:last-child {
    border-bottom: none;
    padding-bottom: 0;
}

.academic-label {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1px;
    color: #91a9c0;
    margin-bottom: 4px;
}

.academic-value {
    font-size: 13px;
    color: #f1f5f9;
    font-weight: 500;
    line-height: 1.5;
}

.team-name {
    color: #5eead4;
    font-size: 16px;
    font-weight: 700;
}

.bank-card, .module-card {
    background: linear-gradient(
        145deg,
        #14283d,
        #101d2c
    );

    border: 1px solid #30475d;
    border-radius: 13px;
    padding: 18px;
    color: #e2e8f0;
    transition: all 0.25s ease;
}

.bank-card:hover, .module-card:hover {
    transform: translateY(-4px);
    border-color: #5eead4;
    box-shadow: 0 8px 24px rgba(20,184,166,0.18);
}

.bank-card {
    min-height: 115px;
}

.bank-card strong {
    display: block;
    font-size: 19px;
    margin: 8px 0;
}

.ticker {
    font-family: monospace;
    color: #5eead4;
    font-size: 12px;
}

.module-card {
    min-height: 140px;
    margin-top: 10px;
}

.module-card strong {
    display: block;
    font-size: 17px;
    margin-bottom: 8px;
}

.module-card p {
    color: #bdcddd;
    font-size: 13px;
    line-height: 1.6;
    margin: 0;
}

.stButton > button {
    border-radius: 8px;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    border-color: #5eead4;
    transform: translateY(-2px);
}

.footer {
    text-align: center;
    padding: 20px 0;
    color: #94a3b8;
    font-size: 12px;
    line-height: 1.8;
}

@media (prefers-reduced-motion: reduce) {
    .bank-card, .module-card, .stButton > button {
        transition: none;
        transform: none !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# MODULE CONFIGURATION
# ============================================================

MODULE_GROUPS = {

    "Banking Sector Research": {

        "Portfolio Analysis":
            ("portfolio", "render"),

        "Portfolio Optimization":
            ("portfolio_optimization", "render"),

        "GARCH Modelling":
            ("garch", "render"),

        "Algorithmic Trading":
            ("algorithmic_trading", "render"),

        "Moving Averages":
            ("moving_averages", "render"),

        "Financial Analytics":
            ("analytics", "render"),

        "Bank Fundamentals":
            ("bank_fundamentals", "render"),

        "Bank Valuation":
            ("bank_valuation", "render"),

        "ARDL & Econometric Analysis":
            ("econometric_analysis", "render"),

        "ARDL Modelling":
            ("ardl", "render"),

    },

    "Risk Management & Machine Learning": {

        "Credit Risk & Loan Default Prediction":
            ("credit_risk", "render"),

        "Market Risk Analysis":
            ("market_risk", "render"),

        "Banking Stress Testing":
            ("stress_testing", "render"),

        "Fraud Analytics":
            ("fraud_analytics", "render"),

        "Machine Learning Analysis":
            ("classification", "render"),

    },

    "Cross-Sector Equity Research": {

        "HRSSGY Stock Portfolio":
            ("stock_portfolio", "render"),

        "HRSSGY Equity Portfolio":
            ("equity_research", "render_portfolio"),

        "Equity Portfolio Optimization":
            ("equity_research", "render_optimization"),

        "Equity Algorithmic Trading":
            ("equity_research", "render_algorithmic"),

        "Equity ARDL Modelling":
            ("equity_research", "render_ardl"),

    }
}


# ============================================================
# CHECK AVAILABLE MODULES
# ============================================================

def module_exists(module_name):

    try:
        return (
            importlib.util.find_spec(
                f"modules.{module_name}"
            ) is not None
        )

    except (ImportError, ModuleNotFoundError, ValueError):
        return False


available_groups = {}

for category, modules in MODULE_GROUPS.items():

    available_modules = {}

    for name, configuration in modules.items():

        module_name, function_name = configuration

        if module_exists(module_name):

            available_modules[name] = configuration

    if available_modules:

        available_groups[category] = available_modules


# ============================================================
# SIDEBAR BRANDING
# ============================================================

st.sidebar.markdown("""
<div class="brand">QuantLab</div>

<div class="brand-sub">
Financial Intelligence &amp; Quantitative Research
</div>
""", unsafe_allow_html=True)


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

sections = ["Home"] + list(available_groups.keys())

selected_section = st.sidebar.radio(
    "Research Section",
    sections,
    key="research_section"
)

if selected_section == "Home":

    selected_page = "Home"

else:

    selected_page = st.sidebar.radio(
        "Select Module",
        list(available_groups[selected_section].keys()),
        key=f"page_{selected_section}"
    )


st.sidebar.divider()


# ============================================================
# ACADEMIC INFORMATION
# ============================================================

st.sidebar.markdown("""
<div class="academic-card">

    <div class="academic-section">
        <div class="academic-label">
            INSTITUTION
        </div>
        <div class="academic-value">
            NMIMS Bengaluru
        </div>
    </div>

    <div class="academic-section">
        <div class="academic-label">
            FACULTY MENTOR
        </div>
        <div class="academic-value">
            Dr. Neha Chhabra Roy
        </div>
    </div>

    <div class="academic-section">
        <div class="academic-label">
            DEVELOPED BY
        </div>
        <div class="team-name">
            HRSSGY QuantLab
        </div>
        <div class="academic-value">
            Group 11
        </div>
    </div>

</div>
""", unsafe_allow_html=True)

st.sidebar.caption(
    "Academic Research | Educational Use Only"
)


# ============================================================
# ANIMATED HOMEPAGE HERO
# ============================================================

HERO = """
<!DOCTYPE html>

<html>

<head>

<meta name="viewport"
content="width=device-width, initial-scale=1">

<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
}

.hero {
    position: relative;
    isolation: isolate;
    overflow: hidden;
    height: 330px;
    border-radius: 18px;
    padding: 32px 38px;

    background:
        radial-gradient(
            ellipse at top right,
            #173b50,
            transparent 60%
        ),
        radial-gradient(
            ellipse at bottom left,
            #103b3c,
            transparent 65%
        ),
        #091421;

    border: 1px solid #294158;
    color: #f8fafc;
}

canvas {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: -1;
    pointer-events: none;
}

.eyebrow {
    color: #5eead4;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

h1 {
    font-size: clamp(42px, 7vw, 76px);
    margin: 12px 0 6px;
    letter-spacing: -2px;
    line-height: 1.1;
}

h2 {
    font-size: clamp(18px, 2.6vw, 28px);
    color: #5eead4;
    font-weight: 500;
    margin: 8px 0 18px;
}

.type {
    font-size: 17px;
    color: #cbd5e1;
    min-height: 28px;
}

.type b {
    color: #5eead4;
}

p {
    font-size: 14px;
    color: #c3d1e0;
    line-height: 1.6;
    max-width: 760px;
}

.credit {
    font-size: 12px;
    color: #aebfd0;
}

@media(max-width: 550px) {

    .hero {
        padding: 22px;
        height: 330px;
    }

    h1 {
        font-size: 48px;
    }

    h2 {
        font-size: 18px;
    }

    p {
        font-size: 12px;
    }

}

</style>

</head>

<body>

<section class="hero" id="hero">

<canvas id="particles"></canvas>

<div class="eyebrow">
NMIMS BENGALURU &nbsp; | &nbsp; GROUP 11
</div>

<h1>QuantLab</h1>

<h2>Financial Intelligence &amp; Quantitative Research</h2>

<div class="type">
Exploring <b id="typing">financial markets.</b>
</div>

<p>
A quantitative financial research platform integrating
banking sector analysis, portfolio optimisation,
econometrics, machine learning and algorithmic trading.
</p>

<div class="credit">
HRSSGY QuantLab |
Faculty Mentor: Dr. Neha Chhabra Roy
</div>

</section>

<script>

const hero = document.getElementById("hero");
const canvas = document.getElementById("particles");
const ctx = canvas.getContext("2d");

const reducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
).matches;

let width;
let height;
let particles = [];

let mouse = {
    x: -1000,
    y: -1000
};

function resize() {

    width = hero.clientWidth;
    height = hero.clientHeight;

    const dpi = Math.min(
        window.devicePixelRatio || 1,
        2
    );

    canvas.width = width * dpi;
    canvas.height = height * dpi;

    ctx.setTransform(dpi, 0, 0, dpi, 0, 0);

    particles = Array.from(
        {
            length: Math.min(
                70,
                Math.max(25, Math.floor(width / 15))
            )
        },

        () => ({
            x: Math.random() * width,
            y: Math.random() * height,
            vx: (Math.random() - 0.5) * 0.6,
            vy: (Math.random() - 0.5) * 0.6
        })
    );

}

hero.addEventListener("pointermove", event => {

    const rect = hero.getBoundingClientRect();

    mouse.x = event.clientX - rect.left;
    mouse.y = event.clientY - rect.top;

});

hero.addEventListener("pointerleave", () => {

    mouse.x = -1000;
    mouse.y = -1000;

});

function drawLine(x1, y1, x2, y2, opacity) {

    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);

    ctx.strokeStyle =
        "rgba(94,234,212," + opacity + ")";

    ctx.lineWidth = 0.7;
    ctx.stroke();

}

function animate() {

    ctx.clearRect(0, 0, width, height);

    if (!reducedMotion) {

        const glow = ctx.createRadialGradient(
            mouse.x,
            mouse.y,
            0,
            mouse.x,
            mouse.y,
            180
        );

        glow.addColorStop(
            0,
            "rgba(45,212,191,0.20)"
        );

        glow.addColorStop(
            1,
            "rgba(45,212,191,0)"
        );

        ctx.fillStyle = glow;
        ctx.fillRect(0, 0, width, height);

    }

    particles.forEach((particle, i) => {

        if (!reducedMotion) {

            particle.x += particle.vx;
            particle.y += particle.vy;

            if (
                particle.x < 0 ||
                particle.x > width
            ) {
                particle.vx *= -1;
            }

            if (
                particle.y < 0 ||
                particle.y > height
            ) {
                particle.vy *= -1;
            }

        }

        ctx.beginPath();

        ctx.arc(
            particle.x,
            particle.y,
            1.6,
            0,
            Math.PI * 2
        );

        ctx.fillStyle = "#5eead4";
        ctx.fill();

        for (
            let j = i + 1;
            j < particles.length;
            j++
        ) {

            const other = particles[j];

            const distance = Math.hypot(
                particle.x - other.x,
                particle.y - other.y
            );

            if (distance < 110) {

                drawLine(
                    particle.x,
                    particle.y,
                    other.x,
                    other.y,
                    (1 - distance / 110) * 0.3
                );

            }

        }

        const mouseDistance = Math.hypot(
            particle.x - mouse.x,
            particle.y - mouse.y
        );

        if (
            !reducedMotion &&
            mouseDistance < 150
        ) {

            drawLine(
                particle.x,
                particle.y,
                mouse.x,
                mouse.y,
                (1 - mouseDistance / 150) * 0.7
            );

        }

    });

    if (!reducedMotion) {
        requestAnimationFrame(animate);
    }

}

resize();
animate();

window.addEventListener("resize", () => {

    resize();

    if (reducedMotion) {
        animate();
    }

});


const words = [

    "banking sector performance.",
    "portfolio optimisation.",
    "algorithmic trading.",
    "financial risk management.",
    "machine learning.",
    "ARDL econometrics."

];

let wordIndex = 0;
let characterIndex = 0;
let deleting = false;

function typeWriter() {

    const word = words[wordIndex];

    document.getElementById(
        "typing"
    ).textContent = word.substring(
        0,
        characterIndex
    );

    let speed = deleting ? 30 : 65;

    if (!deleting &&
        characterIndex < word.length) {

        characterIndex++;

    } else if (!deleting) {

        deleting = true;
        speed = 1500;

    } else if (characterIndex > 0) {

        characterIndex--;

    } else {

        deleting = false;

        wordIndex = (
            wordIndex + 1
        ) % words.length;

    }

    setTimeout(typeWriter, speed);

}

if (!reducedMotion) {
    typeWriter();
}

</script>

</body>
</html>
"""


# ============================================================
# MODULE DESCRIPTIONS
# ============================================================

DESCRIPTIONS = {

    "Portfolio Analysis":
        "Compare portfolio performance, returns, risk and diversification.",

    "Portfolio Optimization":
        "Explore efficient frontiers, minimum-risk and optimal portfolios.",

    "GARCH Modelling":
        "Estimate financial volatility and volatility persistence.",

    "Algorithmic Trading":
        "Backtest systematic trading strategies using historical data.",

    "Moving Averages":
        "Analyse price trends and simple moving average indicators.",

    "Financial Analytics":
        "Compare descriptive statistics, returns and asset correlations.",

    "Bank Fundamentals":
        "Explore the financial fundamentals of banking institutions.",

    "Bank Valuation":
        "Compare banking valuation measures and financial performance.",

    "Credit Risk & Loan Default Prediction":
        "Explore credit classification and default prediction models.",

    "Market Risk Analysis":
        "Measure market exposure, volatility and potential losses.",

    "Banking Stress Testing":
        "Evaluate hypothetical adverse banking scenarios.",

    "Fraud Analytics":
        "Explore machine learning applications in fraud detection.",

    "Machine Learning Analysis":
        "Compare Logistic Regression, Decision Tree and Random Forest.",

    "ARDL & Econometric Analysis":
        "Study dynamic relationships between financial time series.",

    "ARDL Modelling":
        "Evaluate autoregressive distributed lag relationships.",

    "HRSSGY Stock Portfolio":
        "Analyse the portfolio of stocks selected using group initials.",

    "HRSSGY Equity Portfolio":
        "Explore cross-sector diversification and equity returns.",

    "Equity Portfolio Optimization":
        "Calculate efficient allocations across selected equity stocks.",

    "Equity Algorithmic Trading":
        "Compare rule-based trading strategies across equity stocks.",

    "Equity ARDL Modelling":
        "Analyse lagged relationships across equity market returns."

}


# ============================================================
# NAVIGATION FUNCTIONS
# ============================================================

def navigate_to(section, page):

    st.session_state["research_section"] = section

    st.session_state[f"page_{section}"] = page


def display_module_card(section, title):

    description = DESCRIPTIONS.get(
        title,
        "Explore quantitative financial analysis."
    )

    st.markdown(
        f"""
        <div class="module-card">
            <strong>{title}</strong>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.button(
        "Open Module",
        key=f"open_{section}_{title}",
        on_click=navigate_to,
        args=(section, title),
        use_container_width=True
    )


# ============================================================
# HOME PAGE
# ============================================================

if selected_page == "Home":

    components.html(
        HERO,
        height=340,
        scrolling=False
    )

    st.subheader("Selected Banking Institutions")

    banks = {

        "City Union Bank": "CUB.NS",
        "HDFC Bank": "HDFCBANK.NS",
        "Federal Bank": "FEDERALBNK.NS",
        "Axis Bank": "AXISBANK.NS"

    }

    columns = st.columns(4)

    for index, (bank, ticker) in enumerate(
        banks.items()
    ):

        bank_type = (
            "Primary Bank"
            if bank == "City Union Bank"
            else "Peer Bank"
        )

        with columns[index]:

            st.markdown(
                f"""
                <div class="bank-card">

                    <span class="ticker">
                        {ticker}
                    </span>

                    <strong>
                        {bank}
                    </strong>

                    <span>
                        {bank_type}
                    </span>

                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()

    for category, modules in available_groups.items():

        st.subheader(category)

        if category == "Cross-Sector Equity Research":

            st.caption(
                "Equity research based on the "
                "initials of HRSSGY Group 11."
            )

        module_names = list(modules.keys())

        for start in range(
            0,
            len(module_names),
            3
        ):

            columns = st.columns(3)

            for column, module_title in zip(
                columns,
                module_names[start:start + 3]
            ):

                with column:

                    display_module_card(
                        category,
                        module_title
                    )

        st.divider()


# ============================================================
# RENDER SELECTED ANALYTICAL MODULE
# ============================================================

else:

    try:

        module_name, function_name = (
            available_groups
            [selected_section]
            [selected_page]
        )

        module = importlib.import_module(
            f"modules.{module_name}"
        )

        render_function = getattr(
            module,
            function_name,
            None
        )

        if callable(render_function):

            render_function()

        else:

            st.error(
                f"The module {module_name}.py "
                f"does not contain a callable "
                f"{function_name}() function."
            )

    except Exception as e:

        st.error(
            f"Unable to load {selected_page}: {e}"
        )

        st.info(
            "Check the module file, its dependencies "
            "and its render function."
        )


# ============================================================
# FOOTER
# ============================================================

st.markdown("""
<div class="footer">

    <strong>
        QuantLab
    </strong>

    <br>

    HRSSGY | Group 11 | NMIMS Bengaluru

    <br>

    Faculty Mentor: Dr. Neha Chhabra Roy

    <br>

    © 2026 QuantLab · Academic Research Project

    <br>

    For educational and research purposes only.
    Not an investment recommendation.

</div>
""", unsafe_allow_html=True)
