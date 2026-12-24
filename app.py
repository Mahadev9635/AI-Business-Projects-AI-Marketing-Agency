import streamlit as st
import pandas as pd
from openai import OpenAI
from datetime import datetime

st.set_page_config(
    page_title="AI Marketing Studio",
    page_icon="📈",
    layout="wide"
)

st.markdown("""
<style>
.block-container {padding-top: 2rem; max-width: 1250px;}
[data-testid="stMetric"] {
    background: rgba(128,128,128,.08);
    padding: 16px;
    border-radius: 12px;
}
.stButton button {border-radius: 9px; font-weight: 600;}
</style>
""", unsafe_allow_html=True)

st.title("📈 AI Marketing Studio")
st.caption("Your AI-powered workspace for campaigns, content and marketing strategy.")

if "history" not in st.session_state:
    st.session_state.history = []

if "generated" not in st.session_state:
    st.session_state.generated = ""

# Provider configuration
st.sidebar.title("⚙️ AI Settings")

providers = {
    "Gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/", "gemini-3.5-flash-lite"),
    "Groq": ("https://api.groq.com/openai/v1", "llama-3.3-70b-versatile"),
    "OpenAI": ("https://api.openai.com/v1", "gpt-4o-mini"),
    "OpenRouter": ("https://openrouter.ai/api/v1", "openai/gpt-4o-mini"),
    "DeepSeek": ("https://api.deepseek.com", "deepseek-chat"),
    "Mistral": ("https://api.mistral.ai/v1", "mistral-small-latest"),
    "Custom": ("", "")
}

provider = st.sidebar.selectbox("AI Provider", list(providers))
default_url, default_model = providers[provider]

base_url = st.sidebar.text_input("API Base URL", value=default_url)
model = st.sidebar.text_input("Model", value=default_model)
api_key = st.sidebar.text_input("Your API Key", type="password")

st.sidebar.caption("Your API key is used for this session only. Do not share it.")

def generate(prompt):
    if not api_key:
        st.error("Please enter your API key in the sidebar.")
        return None

    try:
        client = OpenAI(api_key=api_key, base_url=base_url or None)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert digital marketing strategist and agency. "
                        "Create practical, original, professional marketing material. "
                        "Use clear headings, actionable advice and realistic claims. "
                        "Never invent customer testimonials, statistics or guarantees. "
                        "Adapt language and tone to the requested audience."
                    )
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        result = response.choices[0].message.content
        if not result:
            st.error("The AI returned an empty response.")
            return None

        st.session_state.generated = result
        st.session_state.history.insert(0, {
            "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "Provider": provider,
            "Model": model,
            "Task": prompt[:150],
            "Output": result
        })
        return result

    except Exception as e:
        st.error(f"AI request failed: {e}")
        return None

# Dashboard
a, b, c = st.columns(3)
a.metric("Generated assets", len(st.session_state.history))
b.metric("AI Provider", provider)
c.metric("Workspace", "Marketing")

st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Campaign Planner",
    "Social Media",
    "Ads & Email",
    "SEO Studio",
    "History & Export"
])

with tab1:
    st.subheader("🎯 Marketing Campaign Planner")
    with st.form("campaign_form"):
        brand = st.text_input("Brand / Business name")
        product = st.text_input("Product or service")
        audience = st.text_input("Target audience")
        goal = st.selectbox(
            "Campaign objective",
            ["Brand Awareness", "Lead Generation", "Website Traffic",
             "Sales & Conversions", "Product Launch", "Customer Retention"]
        )
        budget = st.text_input("Campaign budget", placeholder="Example: ₹10,000 per month")
        platforms = st.multiselect(
            "Marketing platforms",
            ["Instagram", "Facebook", "LinkedIn", "YouTube",
             "Google Ads", "Email", "Website"],
            default=["Instagram", "Facebook"]
        )
        tone = st.selectbox("Brand voice", ["Professional", "Friendly", "Premium", "Creative", "Informative"])
        campaign_submit = st.form_submit_button("Create Campaign Strategy", type="primary")

    if campaign_submit:
        if not brand.strip() or not product.strip() or not audience.strip():
            st.warning("Please enter brand, product and target audience.")
        else:
            prompt = f"""
Create a detailed marketing campaign strategy.

Brand: {brand}
Product/service: {product}
Target audience: {audience}
Objective: {goal}
Budget: {budget or 'Not specified'}
Platforms: {', '.join(platforms)}
Brand voice: {tone}

Include:
1. Campaign concept and positioning
2. Audience insights and customer pain points
3. Platform-wise strategy
4. Content ideas
5. Suggested campaign schedule
6. Budget allocation suggestions if budget is supplied
7. KPIs and measurement plan
8. Practical next steps

Do not guarantee sales or results.
"""
            with st.spinner("Creating campaign strategy..."):
                result = generate(prompt)
            if result:
                st.markdown(result)

with tab2:
    st.subheader("📱 Social Media Content Studio")
    with st.form("social_form"):
        social_brand = st.text_input("Brand name", key="social_brand")
        topic = st.text_input("Post topic or product", key="social_topic")
        platform = st.selectbox(
            "Platform",
            ["Instagram", "Facebook", "LinkedIn", "YouTube", "X"]
        )
        content_type = st.selectbox(
            "Content format",
            ["Post", "Carousel", "Reel Script", "Story", "Video Script"]
        )
        social_tone = st.selectbox(
            "Writing tone",
            ["Engaging", "Professional", "Funny", "Educational", "Inspirational"]
        )
        language = st.selectbox("Language", ["English", "Hindi", "Hinglish"])
        social_submit = st.form_submit_button("Generate Social Content", type="primary")

    if social_submit:
        if not topic.strip():
            st.warning("Enter a topic first.")
        else:
            prompt = f"""
Create ready-to-edit {content_type} content for {platform}.

Brand: {social_brand or 'Not specified'}
Topic: {topic}
Tone: {social_tone}
Language: {language}

Include:
- Strong opening hook
- Main content suitable for the selected format
- Relevant call to action
- Relevant hashtags where appropriate
- Visual/design suggestion

Keep it platform-appropriate and avoid misleading claims.
"""
            with st.spinner("Creating social content..."):
                result = generate(prompt)
            if result:
                st.markdown(result)

with tab3:
    st.subheader("📢 Advertisement & Email Generator")
    with st.form("ads_form"):
        ad_brand = st.text_input("Business / Brand", key="ad_brand")
        offer = st.text_input("Product, service or offer")
        ad_audience = st.text_input("Target customer")
        asset_type = st.selectbox(
            "What do you want to create?",
            ["Google Search Ad", "Facebook / Instagram Ad",
             "LinkedIn Ad", "Promotional Email", "Welcome Email",
             "Product Launch Email", "Sales Landing Page Copy"]
        )
        ad_goal = st.text_input("Main call to action", placeholder="Example: Book a demo")
        ad_submit = st.form_submit_button("Generate Marketing Copy", type="primary")

    if ad_submit:
        if not offer.strip() or not ad_audience.strip():
            st.warning("Enter the offer and target customer.")
        else:
            prompt = f"""
Write professional {asset_type} copy.

Brand: {ad_brand or 'Not specified'}
Offer: {offer}
Target audience: {ad_audience}
Call to action: {ad_goal or 'Suggest an appropriate CTA'}

Provide:
- Three headline variations
- Main copy
- Short version
- Call to action
- Suggested audience angle
- A/B testing ideas

Do not make unsupported claims, fake discounts or false guarantees.
"""
            with st.spinner("Writing marketing copy..."):
                result = generate(prompt)
            if result:
                st.markdown(result)

with tab4:
    st.subheader("🔎 SEO Content Studio")
    with st.form("seo_form"):
        seo_topic = st.text_input("Article / Page topic")
        keyword = st.text_input("Primary keyword")
        secondary = st.text_input("Secondary keywords")
        seo_type = st.selectbox(
            "Content type",
            ["SEO Blog Article", "Website Landing Page",
             "Product Description", "Meta Tags", "FAQ Content"]
        )
        seo_language = st.selectbox("SEO content language", ["English", "Hindi", "Hinglish"])
        seo_submit = st.form_submit_button("Generate SEO Content", type="primary")

    if seo_submit:
        if not seo_topic.strip() or not keyword.strip():
            st.warning("Enter a topic and primary keyword.")
        else:
            prompt = f"""
Create useful {seo_type}.

Topic: {seo_topic}
Primary keyword: {keyword}
Secondary keywords: {secondary}
Language: {seo_language}

Include:
- Search intent
- SEO-friendly title
- Meta description
- Structured headings
- Helpful original content
- Natural keyword placement
- FAQ section where relevant

Avoid keyword stuffing and do not promise search ranking positions.
"""
            with st.spinner("Creating SEO content..."):
                result = generate(prompt)
            if result:
                st.markdown(result)

with tab5:
    st.subheader("📚 Generation History")
    if st.session_state.history:
        for i, item in enumerate(st.session_state.history):
            with st.expander(f"{item['Date']} — {item['Task']}"):
                st.caption(f"{item['Provider']} | {item['Model']}")
                st.markdown(item["Output"])

        df = pd.DataFrame(st.session_state.history)
        st.download_button(
            "Download History as CSV",
            df.to_csv(index=False).encode("utf-8-sig"),
            file_name="marketing_history.csv",
            mime="text/csv"
        )

        if st.button("Clear Session History"):
            st.session_state.history = []
            st.session_state.generated = ""
            st.rerun()
    else:
        st.info("No generated content yet. Start with one of the marketing tools.")

st.divider()
st.caption(
    "AI Marketing Studio | Review and fact-check generated content before publishing. "
    "History is session-based and is not permanently stored."
)
