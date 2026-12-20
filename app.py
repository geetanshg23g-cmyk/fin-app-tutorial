import streamlit as st
import streamlit.components.v1 as components

from modules import moving_averages
from modules import garch
from modules import algorithmic_trading
from modules import portfolio
from modules import analytics
from modules import portfolio_optimization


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
# CUSTOM WEBSITE STYLING
# ============================================================

st.markdown("""
<style>

.stApp {
    background-image:
        radial-gradient(
            ellipse at top right,
            rgba(20, 184, 166, 0.07),
            transparent 45%
        );
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    border-right: 1px solid rgba(100, 116, 139, 0.25);
}

/* Animated buttons */

.stButton > button {
    width: 100%;
    border-radius: 10px;
    font-weight: 600;
    min-height: 45px;
    transition: all 0.25s ease;
}

.stButton > button:hover {
    transform: translateY(-3px);
    border-color: #14b8a6;
    color: #14b8a6;
    box-shadow: 0 5px 24px rgba(20, 184, 166, 0.18);
}

/* Bank cards */

.bank-card {
    background: linear-gradient(
        145deg,
        #10243a,
        #132032
    );
    border: 1px solid #30455a;
    border-radius: 16px;
    padding: 25px 20px;
    min-height: 165px;
    transition: all 0.3s ease;
}

.bank-card:hover {
    transform: translateY(-6px);
    border-color: #5eead4;
    box-shadow: 0 8px 30px rgba(45, 212, 191, 0.18);
}

.bank-card h3 {
    color: #f1f5f9;
    font-size: 21px;
    margin: 10px 0;
}

.bank-ticker {
    color: #5eead4;
    font-family: monospace;
    font-size: 13px;
    letter-spacing: 1px;
}

.bank-description {
    color: #b2c4d6;
    font-size: 14px;
}

/* Module cards */

.module-card {
    background: linear-gradient(
        145deg,
        #142438,
        #101c2b
    );
    border: 1px solid #30455a;
    border-radius: 16px;
    padding: 24px;
    min-height: 200px;
    transition: all 0.3s ease;
}

.module-card:hover {
    transform: translateY(-5px);
    border-color: #5eead4;
    box-shadow: 0 8px 25px rgba(45, 212, 191, 0.15);
}

.module-card h3 {
    color: #f1f5f9;
    font-size: 21px;
}

.module-card p {
    color: #b2c4d6;
    font-size: 14px;
    line-height: 1.65;
}

.module-icon {
    font-size: 30px;
    margin-bottom: 8px;
}

/* Footer */

.project-footer {
    text-align: center;
    color: #94a3b8;
    font-size: 13px;
    padding: 25px 10px;
    line-height: 1.8;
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
""", unsafe_allow_html=True)


# ============================================================
# PAGE NAVIGATION
# ============================================================

pages = {
    "Home": None,
    "Portfolio Analysis": portfolio.render,
    "Portfolio Optimization": portfolio_optimization.render,
    "GARCH Modelling": garch.render,
    "Algorithmic Trading": algorithmic_trading.render,
    "Moving Averages": moving_averages.render,
    "Financial Analytics": analytics.render
}


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

st.sidebar.markdown("""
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
""", unsafe_allow_html=True)
.sidebar-brand {
    font-size: 24px;
    font-weight: 750;
    color: #5eead4;
    line-height: 1.2;
    margin-bottom: 5px;
}

.sidebar-subtitle {
    font-size: 12px;
    color: #94a3b8;
    line-height: 1.5;
    margin-bottom: 5px;
}

.academic-card {
    background: linear-gradient(
        145deg,
        #142438,
        #101c2b
    );
    padding: 16px;
    border: 1px solid #30455a;
    border-radius: 12px;
    margin-top: 8px;
}

.academic-label {
    font-size: 10px;
    font-weight: 600;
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

.team-name {
    color: #5eead4;
    font-size: 17px;
    font-weight: 700;
}

</style>

<div class="sidebar-brand">
    Financial Analytics - 11
</div>

<div class="sidebar-subtitle">
    Quantitative Finance & Research
</div>

""", unsafe_allow_html=True)


st.sidebar.divider()


# Navigation

selected_page = st.sidebar.radio(
    "Navigation",
    options=list(pages.keys()),
    key="navigation"
)


st.sidebar.divider()


# Academic Information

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
    "Data Source: Yahoo Finance"
)

st.sidebar.caption(
    "For academic and educational purposes only."
)
# ============================================================
# ANIMATED HOMEPAGE
# ============================================================

HERO_HTML = """
<!DOCTYPE html>
<html>

<head>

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
    overflow: hidden;
    isolation: isolate;
    height: 445px;
    padding: 42px 45px;
    border-radius: 22px;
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

#particles {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: -1;
    pointer-events: none;
}

.hero-content {
    position: relative;
    max-width: 850px;
}

.category {
    color: #5eead4;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 2px;
}

h1 {
    font-size: clamp(32px, 5.5vw, 74px);
    line-height: 1.08;
    letter-spacing: -2px;
    margin: 24px 0;
    color: #f8fafc;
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
    font-size: 21px;
    color: #cbd5e1;
    min-height: 30px;
}

#typing {
    color: #5eead4;
    font-weight: bold;
    border-right: 2px solid #5eead4;
    padding-right: 4px;
    animation: blink 0.8s infinite;
}

.description {
    max-width: 700px;
    font-size: 16px;
    line-height: 1.8;
    color: #b8c9dc;
}

.credits {
    margin-top: 24px;
    font-size: 13px;
    color: #a1b6cb;
    line-height: 1.7;
}

@keyframes blink {
    50% {
        border-color: transparent;
    }
}

@media (max-width: 600px) {

    .hero {
        padding: 25px;
    }

    h1 {
        letter-spacing: -1px;
        margin: 18px 0;
    }

    .typing-line {
        font-size: 17px;
    }

    .description {
        font-size: 14px;
        line-height: 1.6;
    }

}

@media (prefers-reduced-motion: reduce) {

    #typing {
        animation: none;
        border: none;
    }

}

</style>

</head>

<body>

<section class="hero" id="hero">

    <canvas id="particles" aria-hidden="true"></canvas>

    <div class="hero-content">

        <div class="category">
            QUANTITATIVE FINANCE · BANKING RESEARCH
        </div>

        <h1>
            Financial Analytics - 11
            <br>
            <span class="gradient-text">
                Beyond the numbers.
            </span>
        </h1>

        <div class="typing-line">
            Exploring <span id="typing">banking performance.</span>
        </div>

        <p class="description">
            An interactive quantitative research platform
            analysing the financial performance, market risk,
            volatility and portfolio behaviour of City Union Bank
            and its selected peer banks.
        </p>

        <div class="credits">
            NMIMS Bengaluru | HRSSGY Group 11
            <br>
            Faculty Mentor: Dr. Neha Chhabra Roy
        </div>

    </div>

</section>


<script>

// ============================================================
// INTERACTIVE PARTICLE NETWORK
// ============================================================

const hero = document.getElementById("hero");
const canvas = document.getElementById("particles");
const ctx = canvas.getContext("2d");

const reducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
).matches;

let width;
let height;
let particles = [];

const mouse = {
    x: -1000,
    y: -1000
};

const interactionRadius = 160;
const connectionDistance = 105;


function resizeCanvas() {

    width = hero.clientWidth;
    height = hero.clientHeight;

    const ratio = Math.min(window.devicePixelRatio || 1, 2);

    canvas.width = width * ratio;
    canvas.height = height * ratio;

    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);

    createParticles();
}


function createParticles() {

    particles = [];

    const count = Math.min(
        70,
        Math.max(25, Math.floor(width / 16))
    );

    for (let i = 0; i < count; i++) {

        particles.push({

            x: Math.random() * width,
            y: Math.random() * height,

            vx: (Math.random() - 0.5) * 0.65,
            vy: (Math.random() - 0.5) * 0.65,

            size: Math.random() * 1.7 + 0.7

        });

    }
}


hero.addEventListener("pointermove", function(event) {

    const rect = hero.getBoundingClientRect();

    mouse.x = event.clientX - rect.left;
    mouse.y = event.clientY - rect.top;

});


hero.addEventListener("pointerleave", function() {

    mouse.x = -1000;
    mouse.y = -1000;

});


// ============================================================
// CURSOR GLOW
// ============================================================

function drawGlow() {

    const glow = ctx.createRadialGradient(
        mouse.x,
        mouse.y,
        0,
        mouse.x,
        mouse.y,
        220
    );

    glow.addColorStop(
        0,
        "rgba(45, 212, 191, 0.17)"
    );

    glow.addColorStop(
        1,
        "rgba(45, 212, 191, 0)"
    );

    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, width, height);

}


// ============================================================
// PARTICLE ANIMATION
// ============================================================

function animate() {

    ctx.clearRect(0, 0, width, height);

    if (!reducedMotion) {
        drawGlow();
    }

    particles.forEach(function(particle) {

        if (!reducedMotion) {

            particle.x += particle.vx;
            particle.y += particle.vy;

            if (particle.x < 0 || particle.x > width) {
                particle.vx *= -1;
                particle.x = Math.max(
                    0, Math.min(width, particle.x)
                );
            }

            if (particle.y < 0 || particle.y > height) {
                particle.vy *= -1;
                particle.y = Math.max(
                    0, Math.min(height, particle.y)
                );
            }

        }

        ctx.beginPath();

        ctx.arc(
            particle.x,
            particle.y,
            particle.size,
            0,
            Math.PI * 2
        );

        ctx.fillStyle = "rgba(94, 234, 212, 0.65)";
        ctx.fill();

        const distance = Math.hypot(
            particle.x - mouse.x,
            particle.y - mouse.y
        );

        if (
            !reducedMotion &&
            distance < interactionRadius
        ) {

            ctx.beginPath();

            ctx.moveTo(
                particle.x,
                particle.y
            );

            ctx.lineTo(
                mouse.x,
                mouse.y
            );

            ctx.strokeStyle =
                "rgba(94, 234, 212," +
                (1 - distance / interactionRadius) * 0.65 +
                ")";

            ctx.lineWidth = 0.9;
            ctx.stroke();

        }

    });

    // Connect nearby particles

    for (let i = 0; i < particles.length; i++) {

        for (let j = i + 1; j < particles.length; j++) {

            const p1 = particles[i];
            const p2 = particles[j];

            const distance = Math.hypot(
                p1.x - p2.x,
                p1.y - p2.y
            );

            if (distance < connectionDistance) {

                ctx.beginPath();

                ctx.moveTo(p1.x, p1.y);
                ctx.lineTo(p2.x, p2.y);

                ctx.strokeStyle =
                    "rgba(94, 234, 212," +
                    (1 - distance / connectionDistance) * 0.25 +
                    ")";

                ctx.lineWidth = 0.7;
                ctx.stroke();

            }

        }

    }

    if (!reducedMotion) {
        requestAnimationFrame(animate);
    }

}

resizeCanvas();
animate();

window.addEventListener("resize", function() {

    resizeCanvas();

    if (reducedMotion) {
        animate();
    }

});


// ============================================================
// TYPING ANIMATION
// ============================================================

const words = [

    "banking performance.",
    "portfolio optimization.",
    "market volatility.",
    "algorithmic trading.",
    "financial risk."

];

let wordIndex = 0;
let letterIndex = 0;
let deleting = false;

function typeWriter() {

    const currentWord = words[wordIndex];

    const typingElement =
        document.getElementById("typing");

    typingElement.textContent =
        currentWord.substring(0, letterIndex);

    let speed = deleting ? 35 : 65;

    if (!deleting && letterIndex < currentWord.length) {

        letterIndex++;

    }

    else if (
        !deleting &&
        letterIndex === currentWord.length
    ) {

        deleting = true;
        speed = 1600;

    }

    else if (deleting && letterIndex > 0) {

        letterIndex--;

    }

    else {

        deleting = false;

        wordIndex =
            (wordIndex + 1) % words.length;

        speed = 250;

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
# BANK CARD FUNCTION
# ============================================================

def bank_card(name, ticker, description):

    st.markdown(
        f"""
        <div class="bank-card">
            <div class="bank-ticker">{ticker}</div>
            <h3>{name}</h3>
            <div class="bank-description">
                {description}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# MODULE NAVIGATION FUNCTION
# ============================================================

def open_module(page_name):

    st.session_state["navigation"] = page_name


def module_card(icon, title, description):

    st.markdown(
        f"""
        <div class="module-card">
            <div class="module-icon">{icon}</div>
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.button(
        f"Open {title}",
        key=f"open_{title}",
        on_click=open_module,
        args=(title,)
    )


# ============================================================
# HOME PAGE
# ============================================================

if selected_page == "Home":

    # Animated hero section

    if hasattr(st, "iframe"):

        st.iframe(
            HERO_HTML,
            height=455
        )

    else:

        components.html(
            HERO_HTML,
            height=455,
            scrolling=False
        )

    st.write("")

    # ========================================================
    # SELECTED BANKS
    # ========================================================

    st.subheader("Selected Banking Institutions")

    bank1, bank2, bank3, bank4 = st.columns(4)

    with bank1:

        bank_card(
            "City Union Bank",
            "CUB.NS",
            "Primary Bank"
        )

    with bank2:

        bank_card(
            "HDFC Bank",
            "HDFCBANK.NS",
            "Peer Bank"
        )

    with bank3:

        bank_card(
            "Federal Bank",
            "FEDERALBNK.NS",
            "Peer Bank"
        )

    with bank4:

        bank_card(
            "Axis Bank",
            "AXISBANK.NS",
            "Peer Bank"
        )

    st.divider()


    # ========================================================
    # ANALYTICAL MODULES
    # ========================================================

    st.subheader("Explore Analytical Modules")

    col1, col2, col3 = st.columns(3)

    with col1:

        module_card(
            "📊",
            "Portfolio Analysis",
            "Analyse portfolio allocation, historical returns, "
            "risk and diversification."
        )

    with col2:

        module_card(
            "🎯",
            "Portfolio Optimization",
            "Explore the efficient frontier, minimum risk, "
            "maximum Sharpe ratio and target-return portfolios."
        )

    with col3:

        module_card(
            "📉",
            "GARCH Modelling",
            "Estimate conditional volatility and evaluate "
            "time-varying financial risk."
        )

    st.write("")

    col4, col5, col6 = st.columns(3)

    with col4:

        module_card(
            "🤖",
            "Algorithmic Trading",
            "Backtest rule-based trading strategies and "
            "compare historical performance."
        )

    with col5:

        module_card(
            "📈",
            "Moving Averages",
            "Examine historical price trends and moving "
            "average indicators."
        )

    with col6:

        module_card(
            "🔍",
            "Financial Analytics",
            "Compare descriptive statistics, historical "
            "returns and asset correlations."
        )

    st.divider()


    # ========================================================
    # PROJECT INFORMATION
    # ========================================================

    st.subheader("About the Project")

    st.write(
        "Financial Analytics - 11 is an academic research "
        "project applying quantitative finance, statistical "
        "modelling and computational techniques to the "
        "Indian banking sector."
    )

    info1, info2, info3 = st.columns(3)

    with info1:

        st.markdown("**Institution**")
        st.write("NMIMS Bengaluru")

    with info2:

        st.markdown("**Faculty Mentor**")
        st.write("Dr. Neha Chhabra Roy")

    with info3:

        st.markdown("**Development Team**")
        st.write("HRSSGY | Group 11")

    st.divider()

    st.markdown(
        """
        <div class="project-footer">
            Financial Analytics - 11 | HRSSGY | Group 11
            <br>
            NMIMS Bengaluru
            <br><br>
            Historical market data: Yahoo Finance
            <br>
            Developed for academic and educational purposes.
            <br>
            This application does not constitute investment advice.
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# RENDER SELECTED MODULE
# ============================================================

else:

    pages[selected_page]()
