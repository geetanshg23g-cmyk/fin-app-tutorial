import streamlit as st
import streamlit.components.v1 as components

from modules import moving_averages
from modules import garch
from modules import algorithmic_trading
from modules import portfolio
from modules import analytics
from modules import portfolio_optimization
from modules import equity_research


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Financial Analytics - 11",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM CSS STYLING
# ============================================================

CSS = """
<style>

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.stApp {
    background-image: radial-gradient(
        ellipse at top right,
        rgba(20, 184, 166, 0.06),
        transparent 50%
    );
}

[data-testid="stSidebar"]
[data-testid="stVerticalBlock"] {
    gap: 0.5rem;
}

[data-testid="stSidebar"] hr {
    margin: 10px 0;
}

/* Sidebar branding */

.sidebar-brand {
    font-size: 24px;
    font-weight: 750;
    color: #5eead4;
    line-height: 1.25;
    margin-bottom: 5px;
}

.sidebar-subtitle {
    color: #94a3b8;
    font-size: 12px;
    line-height: 1.5;
}

/* Academic information card */

.academic-card {
    background: linear-gradient(
        145deg,
        #142438,
        #101c2b
    );
    border: 1px solid #30455a;
    border-radius: 12px;
    padding: 14px;
    margin-top: 5px;
}

.academic-section {
    padding: 9px 0;
    border-bottom: 1px solid #2c3e50;
}

.academic-section:first-child {
    padding-top: 0;
}

.academic-section:last-child {
    border-bottom: none;
    padding-bottom: 0;
}

.academic-label {
    font-size: 10px;
    font-weight: 700;
    color: #94a3b8;
    letter-spacing: 1px;
    margin-bottom: 4px;
}

.academic-value {
    color: #f1f5f9;
    font-size: 14px;
    font-weight: 500;
    line-height: 1.4;
}

.team-name {
    color: #5eead4;
    font-size: 17px;
    font-weight: 700;
}

/* Bank and equity cards */

.bank-card {
    background: linear-gradient(
        145deg,
        #14283d,
        #101c2b
    );
    border: 1px solid #30455a;
    border-radius: 14px;
    padding: 18px;
    min-height: 125px;
    margin-bottom: 8px;
    transition: all 0.25s ease;
}

.bank-card:hover {
    transform: translateY(-5px);
    border-color: #5eead4;
    box-shadow: 0 8px 25px rgba(45, 212, 191, 0.15);
}

.bank-card h3 {
    color: #f1f5f9;
    font-size: 19px;
    margin: 8px 0;
}

.bank-ticker {
    color: #5eead4;
    font-family: monospace;
    font-size: 12px;
    letter-spacing: 1px;
}

.bank-description {
    color: #b2c4d6;
    font-size: 13px;
}

/* Analytical module cards */

.module-card {
    background: linear-gradient(
        145deg,
        #142438,
        #101c2b
    );
    border: 1px solid #30455a;
    border-radius: 14px;
    padding: 20px;
    min-height: 155px;
    margin-bottom: 5px;
    transition: all 0.25s ease;
}

.module-card:hover {
    transform: translateY(-4px);
    border-color: #5eead4;
    box-shadow: 0 8px 25px rgba(45, 212, 191, 0.15);
}

.module-card h3 {
    font-size: 18px;
    color: #f1f5f9;
    margin: 8px 0;
}

.module-card p {
    font-size: 13px;
    line-height: 1.6;
    color: #b2c4d6;
    margin: 0;
}

.module-icon {
    font-size: 27px;
}

/* Buttons */

.stButton > button {
    width: 100%;
    min-height: 40px;
    border-radius: 9px;
    font-weight: 600;
    transition: all 0.25s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    border-color: #14b8a6;
    color: #14b8a6;
    box-shadow: 0 5px 20px rgba(20, 184, 166, 0.15);
}

/* Footer */

.project-footer {
    text-align: center;
    color: #94a3b8;
    font-size: 12px;
    line-height: 1.7;
    padding: 15px;
}

@media (prefers-reduced-motion: reduce) {
    .bank-card,
    .module-card,
    .stButton > button {
        transition: none;
        transform: none !important;
    }
}

</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


# ============================================================
# BANKING MODULES
# ============================================================

BANKING_PAGES = {

    "Portfolio Analysis":
        portfolio.render,

    "Portfolio Optimization":
        portfolio_optimization.render,

    "GARCH Modelling":
        garch.render,

    "Algorithmic Trading":
        algorithmic_trading.render,

    "Moving Averages":
        moving_averages.render,

    "Financial Analytics":
        analytics.render

}


# ============================================================
# CROSS-SECTOR EQUITY MODULES
# ============================================================

EQUITY_PAGES = {

    "HRSSGY Equity Portfolio":
        equity_research.render_portfolio,

    "Equity Portfolio Optimization":
        equity_research.render_optimization,

    "Algorithmic Trading Strategies":
        equity_research.render_algorithmic,

    "ARDL Econometric Modelling":
        equity_research.render_ardl

}


BANKING_SECTION = "Banking Sector Research"

EQUITY_SECTION = "Cross-Sector Equity Research"


# ============================================================
# SIDEBAR BRANDING
# ============================================================

st.sidebar.markdown(
    """
<div class="sidebar-brand">Financial Analytics - 11</div>
<div class="sidebar-subtitle">Quantitative Finance &amp; Research</div>
""",
    unsafe_allow_html=True
)

st.sidebar.divider()


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

selected_section = st.sidebar.radio(
    "Research Section",
    [
        "Home",
        BANKING_SECTION,
        EQUITY_SECTION
    ],
    key="research_section"
)


if selected_section == BANKING_SECTION:

    selected_page = st.sidebar.radio(
        "Banking Modules",
        list(BANKING_PAGES.keys()),
        key="bank_page"
    )


elif selected_section == EQUITY_SECTION:

    selected_page = st.sidebar.radio(
        "Equity Modules",
        list(EQUITY_PAGES.keys()),
        key="equity_page"
    )


else:

    selected_page = "Home"


st.sidebar.divider()


# ============================================================
# ACADEMIC INFORMATION
# IMPORTANT: KEEP HTML LEFT-ALIGNED
# ============================================================

ACADEMIC_HTML = """
<div class="academic-card">
<div class="academic-section">
<div class="academic-label">INSTITUTION</div>
<div class="academic-value">NMIMS Bengaluru</div>
</div>
<div class="academic-section">
<div class="academic-label">FACULTY MENTOR</div>
<div class="academic-value">Dr. Neha Chhabra Roy</div>
</div>
<div class="academic-section">
<div class="academic-label">DEVELOPED BY</div>
<div class="team-name">HRSSGY QuantLab</div>
<div class="academic-value">Group 11</div>
</div>
</div>
"""

st.sidebar.markdown(
    ACADEMIC_HTML,
    unsafe_allow_html=True
)

st.sidebar.caption(
    "Yahoo Finance | NSE Listed Stocks"
)

st.sidebar.caption(
    "For academic and educational purposes only."
)


# ============================================================
# ANIMATED HOMEPAGE BANNER
# ============================================================

HERO_HTML = """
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
    height: 350px;
    padding: 32px 38px;
    border-radius: 18px;
    border: 1px solid #294158;
    color: #f8fafc;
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
}

canvas {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: -1;
    pointer-events: none;
}

.category {
    color: #5eead4;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

h1 {
    font-size: clamp(30px, 4.8vw, 60px);
    line-height: 1.1;
    letter-spacing: -1.5px;
    margin: 18px 0;
}

.gradient-text {
    background: linear-gradient(
        90deg,
        #5eead4,
        #60a5fa
    );
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}

.typing-line {
    min-height: 32px;
    color: #cbd5e1;
    font-size: 19px;
}

#typing {
    color: #5eead4;
    font-weight: 700;
}

.description {
    max-width: 800px;
    font-size: 14px;
    line-height: 1.7;
    color: #b8c9dc;
}

.credits {
    margin-top: 15px;
    font-size: 12px;
    line-height: 1.6;
    color: #a1b6cb;
}

@media (max-width: 600px) {

    .hero {
        padding: 20px;
    }

    h1 {
        font-size: 32px;
        letter-spacing: -1px;
    }

    .typing-line {
        font-size: 16px;
    }

    .description {
        font-size: 13px;
    }

}

</style>

</head>

<body>

<section class="hero" id="hero">

<canvas id="particles"></canvas>

<div class="category">
    NMIMS BENGALURU | GROUP 11
</div>

<h1>
    Financial Analytics - 11
    <br>
    <span class="gradient-text">
        Beyond the numbers.
    </span>
</h1>

<div class="typing-line">
    Exploring
    <span id="typing">banking performance.</span>
</div>

<p class="description">
    A quantitative financial research platform combining
    banking sector analysis, cross-sector equity portfolios,
    algorithmic trading, portfolio optimization and
    econometric modelling.
</p>

<div class="credits">
    Developed by HRSSGY QuantLab
    <br>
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


function resizeCanvas() {

    width = hero.clientWidth;
    height = hero.clientHeight;

    const ratio = Math.min(
        window.devicePixelRatio || 1,
        2
    );

    canvas.width = width * ratio;
    canvas.height = height * ratio;

    ctx.setTransform(
        ratio, 0, 0, ratio, 0, 0
    );

    const count = Math.min(
        65,
        Math.max(25, Math.floor(width / 15))
    );

    particles = [];

    for (let i = 0; i < count; i++) {

        particles.push({

            x: Math.random() * width,
            y: Math.random() * height,

            vx: (Math.random() - 0.5) * 0.6,
            vy: (Math.random() - 0.5) * 0.6

        });

    }

}


hero.addEventListener(
    "pointermove",
    function(event) {

        const rect =
            hero.getBoundingClientRect();

        mouse.x =
            event.clientX - rect.left;

        mouse.y =
            event.clientY - rect.top;

    }
);


hero.addEventListener(
    "pointerleave",
    function() {

        mouse.x = -1000;
        mouse.y = -1000;

    }
);


function drawLine(x1, y1, x2, y2, opacity) {

    ctx.beginPath();

    ctx.moveTo(x1, y1);

    ctx.lineTo(x2, y2);

    ctx.strokeStyle =
        "rgba(94,234,212," + opacity + ")";

    ctx.lineWidth = 0.8;

    ctx.stroke();

}


function animate() {

    ctx.clearRect(
        0, 0, width, height
    );


    // Cursor glow

    if (!reducedMotion) {

        const glow = ctx.createRadialGradient(
            mouse.x,
            mouse.y,
            0,
            mouse.x,
            mouse.y,
            200
        );

        glow.addColorStop(
            0,
            "rgba(45,212,191,0.18)"
        );

        glow.addColorStop(
            1,
            "rgba(45,212,191,0)"
        );

        ctx.fillStyle = glow;

        ctx.fillRect(
            0, 0, width, height
        );

    }


    // Moving particles

    for (let i = 0; i < particles.length; i++) {

        const p = particles[i];

        if (!reducedMotion) {

            p.x += p.vx;
            p.y += p.vy;

            if (p.x < 0 || p.x > width) {

                p.vx *= -1;

                p.x = Math.max(
                    0,
                    Math.min(width, p.x)
                );

            }

            if (p.y < 0 || p.y > height) {

                p.vy *= -1;

                p.y = Math.max(
                    0,
                    Math.min(height, p.y)
                );

            }

        }


        // Connect nearby particles

        for (
            let j = i + 1;
            j < particles.length;
            j++
        ) {

            const q = particles[j];

            const distance = Math.hypot(
                p.x - q.x,
                p.y - q.y
            );

            if (distance < 100) {

                drawLine(
                    p.x,
                    p.y,
                    q.x,
                    q.y,
                    (1 - distance / 100) * 0.27
                );

            }

        }


        // Connect particles to cursor

        const mouseDistance = Math.hypot(
            p.x - mouse.x,
            p.y - mouse.y
        );

        if (
            !reducedMotion &&
            mouseDistance < 150
        ) {

            drawLine(
                p.x,
                p.y,
                mouse.x,
                mouse.y,
                (1 - mouseDistance / 150) * 0.65
            );

        }


        // Draw particle

        ctx.beginPath();

        ctx.arc(
            p.x,
            p.y,
            1.5,
            0,
            Math.PI * 2
        );

        ctx.fillStyle = "#5eead4";

        ctx.fill();

    }


    if (!reducedMotion) {

        requestAnimationFrame(animate);

    }

}


resizeCanvas();

animate();


window.addEventListener(
    "resize",
    function() {

        resizeCanvas();

        if (reducedMotion) {

            animate();

        }

    }
);


// ============================================================
// TYPING ANIMATION
// ============================================================

const words = [

    "banking performance.",
    "equity portfolios.",
    "portfolio optimization.",
    "algorithmic trading.",
    "ARDL econometrics.",
    "financial risk."

];

let wordIndex = 0;
let letterIndex = 0;
let deleting = false;


function typeWriter() {

    const word = words[wordIndex];

    document.getElementById(
        "typing"
    ).textContent = word.slice(
        0, letterIndex
    );

    let speed = deleting ? 30 : 60;


    if (
        !deleting &&
        letterIndex < word.length
    ) {

        letterIndex++;

    }

    else if (!deleting) {

        deleting = true;

        speed = 1400;

    }

    else if (letterIndex > 0) {

        letterIndex--;

    }

    else {

        deleting = false;

        wordIndex =
            (wordIndex + 1) % words.length;

        speed = 250;

    }


    setTimeout(
        typeWriter,
        speed
    );

}


if (!reducedMotion) {

    typeWriter();

}

</script>

</body>

</html>
"""


# ============================================================
# NAVIGATION CALLBACK
# ============================================================

def open_module(section, page):

    st.session_state["research_section"] = section

    if section == BANKING_SECTION:

        st.session_state["bank_page"] = page

    else:

        st.session_state["equity_page"] = page


# ============================================================
# STOCK CARD FUNCTION
# ============================================================

def stock_card(name, ticker, description):

    html = f"""
<div class="bank-card">
<div class="bank-ticker">{ticker}</div>
<h3>{name}</h3>
<div class="bank-description">{description}</div>
</div>
"""

    st.markdown(
        html,
        unsafe_allow_html=True
    )


# ============================================================
# MODULE CARD FUNCTION
# ============================================================

def module_card(
    icon,
    title,
    description,
    section
):

    html = f"""
<div class="module-card">
<div class="module-icon">{icon}</div>
<h3>{title}</h3>
<p>{description}</p>
</div>
"""

    st.markdown(
        html,
        unsafe_allow_html=True
    )

    st.button(
        "Open Module",
        key=f"{section}_{title}",
        on_click=open_module,
        args=(section, title),
        use_container_width=True
    )


# ============================================================
# HOME PAGE
# ============================================================

if selected_page == "Home":


    # ========================================================
    # ANIMATED BANNER
    # ========================================================

    components.html(
        HERO_HTML,
        height=360,
        scrolling=False
    )


    # ========================================================
    # BANKING INSTITUTIONS
    # ========================================================

    st.subheader("Selected Banking Institutions")

    bank1, bank2, bank3, bank4 = st.columns(4)


    with bank1:

        stock_card(
            "City Union Bank",
            "CUB.NS",
            "Primary Bank"
        )


    with bank2:

        stock_card(
            "HDFC Bank",
            "HDFCBANK.NS",
            "Peer Bank"
        )


    with bank3:

        stock_card(
            "Federal Bank",
            "FEDERALBNK.NS",
            "Peer Bank"
        )


    with bank4:

        stock_card(
            "Axis Bank",
            "AXISBANK.NS",
            "Peer Bank"
        )


    st.divider()


    # ========================================================
    # BANKING SECTOR RESEARCH MODULES
    # ========================================================

    st.header("Banking Sector Research")

    col1, col2, col3 = st.columns(3)


    with col1:

        module_card(

            "📊",

            "Portfolio Analysis",

            "Analyse portfolio allocation, returns, "
            "risk and diversification.",

            BANKING_SECTION

        )


    with col2:

        module_card(

            "🎯",

            "Portfolio Optimization",

            "Explore efficient frontier, optimal portfolios, "
            "maximum Sharpe ratio and minimum risk.",

            BANKING_SECTION

        )


    with col3:

        module_card(

            "📉",

            "GARCH Modelling",

            "Estimate conditional volatility and "
            "evaluate time-varying financial risk.",

            BANKING_SECTION

        )


    col4, col5, col6 = st.columns(3)


    with col4:

        module_card(

            "🤖",

            "Algorithmic Trading",

            "Backtest rule-based trading strategies and "
            "compare historical performance.",

            BANKING_SECTION

        )


    with col5:

        module_card(

            "📈",

            "Moving Averages",

            "Explore historical stock trends and "
            "moving average indicators.",

            BANKING_SECTION

        )


    with col6:

        module_card(

            "🔍",

            "Financial Analytics",

            "Analyse descriptive statistics, historical "
            "returns and stock correlations.",

            BANKING_SECTION

        )


    st.divider()


    # ========================================================
    # CROSS-SECTOR EQUITY RESEARCH
    # ========================================================

    st.header("Cross-Sector Equity Research")

    st.write(
        "A six-stock equity research portfolio constructed "
        "using the initials of HRSSGY Group 11."
    )


    stock1, stock2, stock3 = st.columns(3)


    with stock1:

        stock_card(

            "HCL Technologies",

            "HCLTECH.NS",

            "Information Technology"

        )


    with stock2:

        stock_card(

            "Reliance Industries",

            "RELIANCE.NS",

            "Diversified Conglomerate"

        )


    with stock3:

        stock_card(

            "Sun Pharma",

            "SUNPHARMA.NS",

            "Pharmaceuticals"

        )


    stock4, stock5, stock6 = st.columns(3)


    with stock4:

        stock_card(

            "Shree Cement",

            "SHREECEM.NS",

            "Cement"

        )


    with stock5:

        stock_card(

            "Godrej Consumer",

            "GODREJCP.NS",

            "FMCG"

        )


    with stock6:

        stock_card(

            "YES Bank",

            "YESBANK.NS",

            "Banking"

        )


    # ========================================================
    # CROSS-SECTOR ANALYTICAL MODULES
    # ========================================================

    st.subheader("Equity Research Modules")

    eq1, eq2 = st.columns(2)


    with eq1:

        module_card(

            "💼",

            "HRSSGY Equity Portfolio",

            "Explore the performance, risk and correlations "
            "of six selected NSE-listed stocks.",

            EQUITY_SECTION

        )


    with eq2:

        module_card(

            "🎯",

            "Equity Portfolio Optimization",

            "Construct efficient portfolios using historical "
            "returns, covariance and target-return optimization.",

            EQUITY_SECTION

        )


    eq3, eq4 = st.columns(2)


    with eq3:

        module_card(

            "⚙️",

            "Algorithmic Trading Strategies",

            "Backtest SMA, RSI, MACD and volume-based "
            "trading strategies.",

            EQUITY_SECTION

        )


    with eq4:

        module_card(

            "📐",

            "ARDL Econometric Modelling",

            "Evaluate autoregressive distributed lag models, "
            "regression coefficients and statistical significance.",

            EQUITY_SECTION

        )


    st.divider()


    # ========================================================
    # PROJECT INFORMATION
    # ========================================================

    st.subheader("About the Project")

    st.write(

        "Financial Analytics - 11 is an academic research "

        "project developed by HRSSGY QuantLab, Group 11, "

        "at NMIMS Bengaluru under the guidance of "

        "Dr. Neha Chhabra Roy. The application combines "

        "financial analytics, portfolio theory, econometrics "

        "and quantitative modelling."

    )


    st.markdown(
        """
<div class="project-footer">
<strong>HRSSGY QuantLab</strong> | Group 11
<br>
NMIMS Bengaluru
<br>
Faculty Mentor: Dr. Neha Chhabra Roy
<br><br>
Historical Market Data: Yahoo Finance
<br>
For educational and academic research purposes only.
<br>
This application does not constitute investment advice.
</div>
""",
        unsafe_allow_html=True
    )


# ============================================================
# RENDER BANKING MODULE
# ============================================================

elif selected_section == BANKING_SECTION:

    BANKING_PAGES[selected_page]()


# ============================================================
# RENDER EQUITY MODULE
# ============================================================

elif selected_section == EQUITY_SECTION:

    EQUITY_PAGES[selected_page]()
