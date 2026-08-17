import streamlit as st
import time


# ============================================================
# IMPORTS
# ============================================================

from database import initialize_database

from auth import (
    create_user,
    login_user
)

from analyzer import (
    analyze_image_metadata,
    format_file_size
)

from detector import detect_image

from detector2 import (
    detect_image_detector2
)

from history import (
    initialize_history_database,
    save_analysis,
    get_analysis_history,
    get_history_statistics
)


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="TruthLens AI",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# INITIALIZE DATABASES
# ============================================================

initialize_database()
initialize_history_database()


# ============================================================
# SESSION STATE
# ============================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None


# ============================================================
# SIMPLE UI STYLING
# ============================================================

st.markdown(
    """
    <style>

    .stApp {
        background:
        linear-gradient(
            135deg,
            #080b18 0%,
            #10162b 50%,
            #080b18 100%
        );
    }

    .main-title {
        text-align: center;
        font-size: 48px;
        font-weight: 800;
        letter-spacing: 3px;
        margin-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        color: #aab3cf;
        font-size: 17px;
        margin-bottom: 30px;
    }

    .robot {
        text-align: center;
        font-size: 85px;
        margin-top: 15px;
        margin-bottom: 5px;
    }

    .small-text {
        text-align: center;
        color: #8d96b3;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_username(user):
    """
    Supports common dictionary formats returned by auth.py.
    """

    if isinstance(user, dict):

        return (
            user.get("username")
            or user.get("user_name")
            or user.get("name")
            or user.get("email")
            or "User"
        )

    return str(user)


def get_detector2_result(result):
    """
    Normalizes the output from detector2.py.

    Your current detector2.py returns:

    {
        'scores': {
            'real': ...,
            'ai_generated': ...
        },
        'labels': {
            0: 'real',
            1: 'ai_generated'
        }
    }
    """

    scores = result.get("scores", {})

    real_probability = float(
        scores.get("real", 0.0)
    )

    ai_probability = float(
        scores.get("ai_generated", 0.0)
    )

    ai_percentage = ai_probability * 100

    real_percentage = real_probability * 100


    # --------------------------------------------------------
    # CLASSIFICATION
    # --------------------------------------------------------

    # Strong AI signal
    if ai_probability >= 0.70:

        final_result = "LIKELY AI-GENERATED"

        result_type = "ai"


    # Strong authentic signal
    elif real_probability >= 0.70:

        final_result = "LIKELY AUTHENTIC"

        result_type = "authentic"


    # Not enough confidence
    else:

        final_result = "INCONCLUSIVE"

        result_type = "uncertain"


    return {
        "ai_probability": ai_probability,
        "real_probability": real_probability,
        "ai_percentage": ai_percentage,
        "real_percentage": real_percentage,
        "result": final_result,
        "result_type": result_type
    }


def get_result_icon(result_type):

    if result_type == "ai":
        return "⚠️"

    if result_type == "authentic":
        return "✅"

    return "🔶"


# ============================================================
# LOGIN SCREEN
# ============================================================

if not st.session_state.logged_in:

    # --------------------------------------------------------
    # ROBOT
    # --------------------------------------------------------

    st.markdown(
        '<div class="robot">🤖</div>',
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # TITLE
    # --------------------------------------------------------

    st.markdown(
        '<div class="main-title">🔎 TRUTHLENS AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'See beyond what your eyes can see. '
        'Detect. Analyze. Verify. 🕵️'
        '</div>',
        unsafe_allow_html=True
    )


    # --------------------------------------------------------
    # TABS
    # --------------------------------------------------------

    login_tab, signup_tab = st.tabs(
        [
            "🔐 Login",
            "✨ Create Account"
        ]
    )


    # ========================================================
    # LOGIN
    # ========================================================

    with login_tab:

        st.markdown("## Welcome back 👋")

        username = st.text_input(
            "👤 Username",
            placeholder="Enter your username",
            key="login_username"
        )

        password = st.text_input(
            "🔐 Password",
            type="password",
            placeholder="Enter your password",
            key="login_password"
        )


        if st.button(
            "🚀 Enter TruthLens",
            use_container_width=True,
            type="primary"
        ):

            if not username or not password:

                st.warning(
                    "🤖 Please enter both username and password."
                )

            else:

                try:

                    user = login_user(
                        username,
                        password
                    )

                    if user:

                        st.session_state.logged_in = True

                        st.session_state.user = user

                        st.session_state.analysis_result = None

                        st.success(
                            "🎉 Login successful! "
                            "TruthLens is ready."
                        )

                        time.sleep(0.5)

                        st.rerun()

                    else:

                        st.error(
                            "❌ Invalid username or password."
                        )

                except Exception as error:

                    st.error(
                        f"Login error: {error}"
                    )


    # ========================================================
    # CREATE ACCOUNT
    # ========================================================

    with signup_tab:

        st.markdown(
            "## Create your TruthLens account ✨"
        )

        new_username = st.text_input(
            "👤 Username",
            placeholder="Choose a username",
            key="signup_username"
        )

        new_email = st.text_input(
            "📧 Email",
            placeholder="Enter your email",
            key="signup_email"
        )

        new_password = st.text_input(
            "🔐 Password",
            type="password",
            placeholder="Create a password",
            key="signup_password"
        )

        confirm_password = st.text_input(
            "🔐 Confirm Password",
            type="password",
            placeholder="Enter password again",
            key="signup_confirm"
        )


        if st.button(
            "✨ Create My Account",
            use_container_width=True,
            type="primary"
        ):

            if (
                not new_username
                or not new_email
                or not new_password
                or not confirm_password
            ):

                st.warning(
                    "🤖 Please fill in all fields."
                )

            elif new_password != confirm_password:

                st.error(
                    "🔐 Passwords don't match."
                )

            elif len(new_password) < 6:

                st.error(
                    "🔐 Password must contain at least 6 characters."
                )

            else:

                try:

                    result = create_user(
                        new_username,
                        new_email,
                        new_password
                    )


                    # ------------------------------------------------
                    # HANDLE DIFFERENT POSSIBLE create_user RETURNS
                    # ------------------------------------------------

                    if isinstance(result, tuple):

                        success = result[0]

                        if len(result) > 1:
                            message = result[1]
                        else:
                            message = "Account created."

                    else:

                        success = bool(result)

                        message = "Account created."


                    if success:

                        st.success(
                            "🎉 Account created successfully!"
                        )

                        st.info(
                            "🤖 Your TruthLens journey begins now. "
                            "Go to the Login tab."
                        )

                    else:

                        st.error(
                            str(message)
                        )

                except Exception as error:

                    st.error(
                        f"Account creation error: {error}"
                    )


    # --------------------------------------------------------
    # FOOTER
    # --------------------------------------------------------

    st.divider()

    st.caption(
        "🔐 TruthLens AI"
    )

    st.caption(
        "AI-powered image authenticity analysis"
    )

    st.caption(
        "Built with ❤️ and a little robot magic 🤖"
    )


# ============================================================
# MAIN APPLICATION
# ============================================================

else:

    user = st.session_state.user

    username = get_username(user)


    # ========================================================
    # SIDEBAR
    # ========================================================

    st.sidebar.title(
        "🔎 TruthLens AI"
    )

    st.sidebar.success(
        f"Logged in as {username}"
    )

    st.sidebar.divider()


    page = st.sidebar.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "🔎 Analyze Image",
            "📜 Analysis History"
        ]
    )


    st.sidebar.divider()


    # --------------------------------------------------------
    # LOGOUT
    # --------------------------------------------------------

    if st.sidebar.button(
        "🚪 Logout",
        use_container_width=True
    ):

        st.session_state.logged_in = False

        st.session_state.user = None

        st.session_state.analysis_result = None

        st.rerun()


    st.sidebar.divider()

    st.sidebar.caption(
        "TruthLens AI 🤖"
    )

    st.sidebar.caption(
        "Detect • Analyze • Verify"
    )


    # ========================================================
    # DASHBOARD
    # ========================================================

    if page == "🏠 Dashboard":

        st.title(
            f"Welcome, {username} 👋"
        )

        st.subheader(
            "AI Image Authenticity Dashboard"
        )

        st.info(
            "Upload an image and let TruthLens "
            "check whether it is likely AI-generated "
            "or authentic."
        )


        # ----------------------------------------------------
        # STATISTICS
        # ----------------------------------------------------

        try:

            statistics = get_history_statistics(
                username
            )

        except Exception:

            statistics = {
                "total": 0,
                "ai": 0,
                "authentic": 0,
                "inconclusive": 0
            }


        col1, col2, col3, col4 = st.columns(4)


        with col1:

            st.metric(
                "🖼️ Images Analyzed",
                statistics["total"]
            )


        with col2:

            st.metric(
                "🤖 Likely AI",
                statistics["ai"]
            )


        with col3:

            st.metric(
                "✅ Likely Authentic",
                statistics["authentic"]
            )


        with col4:

            st.metric(
                "🔶 Inconclusive",
                statistics["inconclusive"]
            )


        st.divider()


        # ----------------------------------------------------
        # HOW IT WORKS
        # ----------------------------------------------------

        st.subheader(
            "🛡️ How TruthLens Works"
        )


        col1, col2, col3 = st.columns(3)


        with col1:

            st.markdown(
                """
                ### 1️⃣ Upload

                Choose a JPG, PNG, JPEG
                or WEBP image.
                """
            )


        with col2:

            st.markdown(
                """
                ### 2️⃣ Analyze

                Two AI detection signals
                inspect the image.
                """
            )


        with col3:

            st.markdown(
                """
                ### 3️⃣ Verify

                TruthLens gives you a
                probabilistic assessment.
                """
            )


        st.divider()


        st.subheader(
            "🤖 Lensy's Tip"
        )

        st.info(
            "The goal isn't to blindly trust a percentage. "
            "Use the result as a signal and consider the "
            "image's source and context too."
        )


    # ========================================================
    # ANALYZE IMAGE
    # ========================================================

    elif page == "🔎 Analyze Image":

        st.title(
            "🔎 Analyze a New Image"
        )

        st.write(
            "Upload an image and let TruthLens "
            "inspect it using multiple AI detection signals."
        )


        # ----------------------------------------------------
        # UPLOAD
        # ----------------------------------------------------

        uploaded_file = st.file_uploader(
            "📤 Choose an image",
            type=[
                "jpg",
                "jpeg",
                "png",
                "webp"
            ]
        )


        if uploaded_file is None:

            st.info(
                "👆 Upload an image to begin."
            )

        else:

            image_bytes = uploaded_file.getvalue()


            # ------------------------------------------------
            # IMAGE METADATA
            # ------------------------------------------------

            try:

                metadata = analyze_image_metadata(
                    image_bytes
                )

            except Exception as error:

                st.error(
                    f"Could not read image information: {error}"
                )

                st.stop()


            # ------------------------------------------------
            # IMAGE PREVIEW
            # ------------------------------------------------

            preview_col, info_col = st.columns(
                [1.2, 1]
            )


            with preview_col:

                st.subheader(
                    "🖼️ Image Preview"
                )

                st.image(
                    image_bytes,
                    caption=uploaded_file.name,
                    use_container_width=True
                )


            with info_col:

                st.subheader(
                    "📋 Image Information"
                )

                st.write(
                    f"**File:** {uploaded_file.name}"
                )

                st.write(
                    f"**Format:** {metadata.get('format', 'Unknown')}"
                )

                st.write(
                    f"**Resolution:** "
                    f"{metadata.get('width', '?')} × "
                    f"{metadata.get('height', '?')}"
                )

                st.write(
                    f"**Color Mode:** "
                    f"{metadata.get('mode', 'Unknown')}"
                )


                try:

                    file_size = format_file_size(
                        metadata.get("size_bytes", 0)
                    )

                except Exception:

                    file_size = (
                        f"{metadata.get('size_bytes', 0)} bytes"
                    )


                st.write(
                    f"**File Size:** {file_size}"
                )


            # ------------------------------------------------
            # DIGITAL FINGERPRINT
            # ------------------------------------------------

            st.divider()

            st.subheader(
                "🔐 Digital Fingerprint"
            )

            st.code(
                metadata["sha256"],
                language="text"
            )

            st.caption(
                "SHA-256 fingerprint of the uploaded file."
            )


            # ------------------------------------------------
            # ANALYZE BUTTON
            # ------------------------------------------------

            st.divider()

            st.subheader(
                "🤖 AI Authenticity Analysis"
            )

            if st.button(
                "🔎 Analyze with AI",
                use_container_width=True,
                type="primary"
            ):

                with st.spinner(
                    "🤖 TruthLens is thinking..."
                ):

                    try:

                        # ============================================
                        # DETECTOR 1
                        # ============================================

                        detector1_result = detect_image(
                            image_bytes
                        )


                        # ============================================
                        # DETECTOR 2
                        # ============================================

                        detector2_raw = (
                            detect_image_detector2(
                                image_bytes
                            )
                        )


                        # ============================================
                        # NORMALIZE DETECTOR 2
                        # ============================================

                        detector2_result = (
                            get_detector2_result(
                                detector2_raw
                            )
                        )


                        # ============================================
                        # SAVE HISTORY
                        # ============================================

                        save_analysis(
                            username=username,
                            filename=uploaded_file.name,
                            sha256=metadata["sha256"],
                            ai_percentage=(
                                detector2_result[
                                    "ai_percentage"
                                ]
                            ),
                            real_percentage=(
                                detector2_result[
                                    "real_percentage"
                                ]
                            ),
                            result=(
                                detector2_result[
                                    "result"
                                ]
                            )
                        )


                        # ============================================
                        # SAVE RESULT IN SESSION
                        # ============================================

                        st.session_state.analysis_result = {
                            "filename": uploaded_file.name,
                            "metadata": metadata,
                            "detector1": detector1_result,
                            "detector2": detector2_result
                        }


                    except Exception as error:

                        st.error(
                            f"❌ Analysis failed: {error}"
                        )

                        st.stop()


            # ------------------------------------------------
            # SHOW RESULT
            # ------------------------------------------------

            if (
                st.session_state.analysis_result
                and
                st.session_state.analysis_result[
                    "filename"
                ] == uploaded_file.name
            ):

                analysis = (
                    st.session_state.analysis_result
                )

                detector1 = analysis["detector1"]

                detector2 = analysis["detector2"]


                st.divider()

                st.subheader(
                    "🤖 TruthLens AI Analysis Result"
                )


                # ============================================
                # FINAL RESULT
                # ============================================

                icon = get_result_icon(
                    detector2["result_type"]
                )


                if detector2["result_type"] == "ai":

                    st.error(
                        f"{icon} {detector2['result']}"
                    )

                elif detector2["result_type"] == "authentic":

                    st.success(
                        f"{icon} {detector2['result']}"
                    )

                else:

                    st.warning(
                        f"{icon} {detector2['result']}"
                    )


                # ============================================
                # MAIN PROBABILITIES
                # ============================================

                st.markdown(
                    "### 🎯 Detection Confidence"
                )


                result_col1, result_col2 = st.columns(2)


                with result_col1:

                    st.metric(
                        "🤖 AI-Generated Probability",
                        f"{detector2['ai_percentage']:.2f}%"
                    )

                    st.progress(
                        min(
                            max(
                                detector2[
                                    "ai_probability"
                                ],
                                0.0
                            ),
                            1.0
                        )
                    )


                with result_col2:

                    st.metric(
                        "✅ Authentic Probability",
                        f"{detector2['real_percentage']:.2f}%"
                    )

                    st.progress(
                        min(
                            max(
                                detector2[
                                    "real_probability"
                                ],
                                0.0
                            ),
                            1.0
                        )
                    )


                # ============================================
                # DETECTOR COMPARISON
                # ============================================

                st.divider()

                st.markdown(
                    "### 🔬 Detector Comparison"
                )


                detector_col1, detector_col2 = (
                    st.columns(2)
                )


                # ============================================
                # DETECTOR 1
                # ============================================

                with detector_col1:

                    st.markdown(
                        "#### 🔬 Detector 1"
                    )


                    fake_percentage = float(
                        detector1.get(
                            "fake_percentage",
                            0
                        )
                    )

                    real_percentage = float(
                        detector1.get(
                            "real_percentage",
                            0
                        )
                    )


                    st.metric(
                        "🤖 AI / Fake Signal",
                        f"{fake_percentage:.2f}%"
                    )


                    st.metric(
                        "✅ Real Signal",
                        f"{real_percentage:.2f}%"
                    )


                    detector1_result = detector1.get(
                        "result",
                        "INCONCLUSIVE"
                    )


                    st.info(
                        detector1_result
                    )


                # ============================================
                # DETECTOR 2
                # ============================================

                with detector_col2:

                    st.markdown(
                        "#### 🧠 Detector 2"
                    )


                    st.metric(
                        "🤖 AI Signal",
                        f"{detector2['ai_percentage']:.2f}%"
                    )


                    st.metric(
                        "✅ Real Signal",
                        f"{detector2['real_percentage']:.2f}%"
                    )


                    st.info(
                        detector2["result"]
                    )


                # ============================================
                # ASSESSMENT
                # ============================================

                st.divider()

                st.markdown(
                    "### 🔍 TruthLens Assessment"
                )


                if detector2["result_type"] == "ai":

                    st.write(
                        "The primary detector found a strong "
                        "signal associated with AI-generated imagery."
                    )


                elif detector2["result_type"] == "authentic":

                    st.write(
                        "The primary detector found a strong "
                        "signal associated with authentic imagery."
                    )


                else:

                    st.write(
                        "The detection signals are not strong "
                        "enough to confidently classify this image."
                    )


                st.caption(
                    "⚠️ This is an AI-based probabilistic assessment. "
                    "It should not be treated as definitive forensic proof."
                )


                st.success(
                    "📜 Analysis saved to your history."
                )


    # ========================================================
    # ANALYSIS HISTORY
    # ========================================================

    elif page == "📜 Analysis History":

        st.title(
            "📜 Analysis History"
        )

        st.write(
            "Your previous TruthLens analyses."
        )


        # ----------------------------------------------------
        # STATISTICS
        # ----------------------------------------------------

        try:

            statistics = get_history_statistics(
                username
            )

        except Exception:

            statistics = {
                "total": 0,
                "ai": 0,
                "authentic": 0,
                "inconclusive": 0
            }


        col1, col2, col3, col4 = st.columns(4)


        with col1:

            st.metric(
                "🖼️ Total",
                statistics["total"]
            )


        with col2:

            st.metric(
                "🤖 AI",
                statistics["ai"]
            )


        with col3:

            st.metric(
                "✅ Authentic",
                statistics["authentic"]
            )


        with col4:

            st.metric(
                "🔶 Inconclusive",
                statistics["inconclusive"]
            )


        st.divider()


        # ----------------------------------------------------
        # GET RECORDS
        # ----------------------------------------------------

        try:

            records = get_analysis_history(
                username
            )

        except Exception as error:

            st.error(
                f"Could not load history: {error}"
            )

            records = []


        if not records:

            st.info(
                "🤖 No analyses yet. "
                "Upload your first image!"
            )

        else:

            for record in records:

                (
                    record_id,
                    filename,
                    sha256,
                    ai_percentage,
                    real_percentage,
                    result,
                    analyzed_at
                ) = record


                # --------------------------------------------
                # ICON
                # --------------------------------------------

                if "AI-GENERATED" in result:

                    icon = "⚠️"

                elif "AUTHENTIC" in result:

                    icon = "✅"

                else:

                    icon = "🔶"


                # --------------------------------------------
                # CARD
                # --------------------------------------------

                with st.container(
                    border=True
                ):

                    st.markdown(
                        f"### {icon} {filename}"
                    )


                    st.write(
                        f"**Result:** {result}"
                    )


                    history_col1, history_col2 = (
                        st.columns(2)
                    )


                    with history_col1:

                        st.metric(
                            "🤖 AI Probability",
                            f"{float(ai_percentage):.2f}%"
                        )


                    with history_col2:

                        st.metric(
                            "✅ Authentic Probability",
                            f"{float(real_percentage):.2f}%"
                        )


                    st.caption(
                        f"🕒 {analyzed_at}"
                    )


                    with st.expander(
                        "🔐 View SHA-256 Fingerprint"
                    ):

                        st.code(
                            sha256,
                            language="text"
                        )


# ============================================================
# END
# ============================================================