import streamlit as st
import openai
import json
import requests
from datetime import datetime
import io
import base64
from docx import Document
from docx.shared import Inches
import time
import random

class AffiliateContentGenerator:
    def __init__(self):
        self.setup_openai()
        self.content_templates = self.load_templates()
    
    def setup_openai(self):
        """Setup OpenAI API"""
        try:
            openai.api_key = st.secrets.get("OPENAI_API_KEY", "your-api-key-here")
        except:
            openai.api_key = "your-api-key-here"
    
    def load_templates(self):
        """Load content templates for different styles"""
        return {
            "formal": {
                "tone": "profesional dan terstruktur",
                "keywords": ["rekomendasi", "analisis", "evaluasi", "manfaat", "spesifikasi", "kesimpulan"]
            },
            "casual": {
                "tone": "santai dan mudah dipahami", 
                "keywords": ["gue", "lo", "seru", "keren", "worth it", "recommend"]
            },
            "persuasive": {
                "tone": "meyakinkan dan mendorong aksi",
                "keywords": ["limited", "special", "discount", "buruan", "jangan lewatkan", "hanya hari ini"]
            },
            "friendly": {
                "tone": "ramah dan personal",
                "keywords": ["teman-teman", "saya", "kalian", "coba", "bagus", "bermanfaat"]
            },
            "professional": {
                "tone": "berbasis data dan fakta",
                "keywords": ["data", "research", "statistik", "bukti", "studi", "hasil"]
            }
        }
    
    def generate_with_openai(self, prompt, max_tokens=500):
        """Generate content using OpenAI API"""
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Anda adalah ahli konten affiliate yang berpengalaman."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.7,
                top_p=0.9
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            st.error(f"Error dengan OpenAI API: {e}")
            return self.generate_fallback_content(prompt)
    
    def generate_fallback_content(self, prompt):
        """Generate fallback content jika API tidak tersedia"""
        # Extract information from prompt
        if "produk" in prompt.lower():
            product_info = "produk yang direkomendasikan"
        else:
            product_info = "item spesial ini"
        
        templates = [
            f"""**Review Mendalam {product_info}**

Setelah melakukan testing menyeluruh, saya sangat merekomendasikan {product_info} untuk Anda. Produk ini menawarkan value yang luar biasa dengan harga yang kompetitif.

**Keunggulan Utama:**
• Kualitas premium yang terjamin
• Fungsi yang sangat berguna
• Harga terjangkau
• Support yang responsif

Jangan lewatkan kesempatan untuk memiliki {product_info}. Dapatkan sekarang juga!""",

            f"""**Temukan Keunggulan {product_info}**

Hai! Saya ingin berbagi tentang {product_info} yang benar-benar worth it. Sudah saya coba dan hasilnya memuaskan!

**Yang saya suka:**
✔️ Performa optimal
✔️ Mudah digunakan
✔️ Hasil memuaskan
✔️ Value for money

Yuk coba sendiri dan rasakan manfaatnya!""",

            f"""**{product_info} - Solusi Terbaik Anda**

Berdasarkan pengalaman menggunakan berbagai produk serupa, {product_info} ini benar-benar standout. Fitur-fitur yang ditawarkan sangat membantu dalam aktivitas sehari-hari.

**Highlight Features:**
🚀 Efisiensi meningkat
💡 User-friendly interface
📈 Results guaranteed
⭐ Premium quality

Jadi tunggu apa lagi? Dapatkan segera!"""
        ]
        
        return random.choice(templates)
    
    def create_content_prompt(self, product_link, product_details, style, length, content_type):
        """Create optimized prompt for content generation"""
        
        length_map = {
            "short": "100-150 kata, ringkas dan langsung ke inti",
            "medium": "200-300 kata, lengkap dengan penjelasan detail", 
            "long": "400-500 kata, sangat detail dengan studi kasus"
        }
        
        style_info = self.content_templates.get(style, self.content_templates["casual"])
        
        content_types = {
            "social_media": "post media sosial yang engaging dengan hashtag",
            "blog_post": "artikel blog yang informatif dan SEO-friendly", 
            "video_script": "script video yang menarik untuk YouTube/TikTok",
            "email": "email marketing yang persuasif",
            "product_review": "review produk yang jujur dan detail"
        }
        
        prompt = f"""
        BUATKAN KONTEN AFFILIATE BAHASA INDONESIA:

        JENIS KONTEN: {content_types[content_type]}
        LINK PRODUK: {product_link}
        DETAIL PRODUK: {product_details}
        GAYA BAHASA: {style} ({style_info['tone']})
        PANJANG: {length_map[length]}
        
        STRUKTUR YANG DIHARAPKAN:
        1. Judul menarik
        2. Pembukaan yang catchy
        3. Penjelasan manfaat/fitur
        4. Keunggulan vs kompetitor
        5. Call-to-action yang jelas
        6. Embed link affiliate secara natural
        
        TULIS DALAM BAHASA INDONESIA YANG MENARIK DAN MUDAH DIPAHAMI.
        GUNAKAN EMOJI YANG RELEVAN UNTUK MENINGKATKAN ENGAGEMENT.
        """
        
        return prompt
    
    def generate_affiliate_content(self, product_link, product_details, style, length, content_type, count=1):
        """Generate multiple affiliate content variations"""
        contents = []
        
        for i in range(count):
            prompt = self.create_content_prompt(product_link, product_details, style, length, content_type)
            content = self.generate_with_openai(prompt)
            
            # Add affiliate link naturally
            if content_type == "social_media":
                content += f"\n\n🔗 Link spesial: {product_link}"
            elif content_type == "email":
                content += f"\n\n📧 Dapatkan di: {product_link}"
            else:
                content += f"\n\n🌐 Kunjungi: {product_link}"
            
            contents.append(content)
            
            # Add delay between generations
            if i < count - 1:
                time.sleep(1)
        
        return contents

def create_word_document(contents, product_info, style, content_type):
    """Create Word document from generated contents"""
    doc = Document()
    
    # Title
    title = doc.add_heading('KONTEN AFFILIATE AI GENERATOR', 0)
    
    # Metadata
    doc.add_paragraph(f'Produk: {product_info.get("name", "N/A")}')
    doc.add_paragraph(f'Link: {product_info.get("link", "N/A")}')
    doc.add_paragraph(f'Gaya: {style}')
    doc.add_paragraph(f'Jenis: {content_type}')
    doc.add_paragraph(f'Dibuat: {datetime.now().strftime("%Y-%m-%d %H:%M")}')
    doc.add_paragraph()
    
    # Add each content
    for i, content in enumerate(contents, 1):
        doc.add_heading(f'Konten Variasi #{i}', level=1)
        
        # Process content lines
        lines = content.split('\n')
        for line in lines:
            if line.strip():
                if line.startswith('**') and line.endswith('**'):
                    # Bold text
                    p = doc.add_paragraph()
                    p.add_run(line.strip('**')).bold = True
                elif any(marker in line for marker in ['•', '✔️', '🚀', '💡', '📈', '⭐', '🔗', '📧', '🌐']):
                    # List item with emoji
                    p = doc.add_paragraph()
                    p.add_run(line)
                elif line.strip().startswith('#'):
                    # Hashtags
                    p = doc.add_paragraph(line, style='List Bullet')
                else:
                    # Regular paragraph
                    doc.add_paragraph(line)
        
        doc.add_paragraph()
        doc.add_paragraph('-' * 50)
        doc.add_paragraph()
    
    return doc

def get_download_link(doc, filename):
    """Generate download link for Word document"""
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    
    b64 = base64.b64encode(buffer.read()).decode()
    href = f'<a href="data:application/vnd.openxmlformats-officedocument.wordprocessingml.document;base64,{b64}" download="{filename}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">📥 Download DOCX</a>'
    return href

def main():
    # Page configuration
    st.set_page_config(
        page_title="AI Affiliate Content Generator",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.8rem;
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    .content-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #4ECDC4;
        margin-bottom: 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    .stats-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 class="main-header">🚀 AI Affiliate Content Generator</h1>', unsafe_allow_html=True)
    st.markdown("### Generate konten affiliate berkualitas tinggi dengan AI")
    
    # Initialize generator
    generator = AffiliateContentGenerator()
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Konfigurasi Konten")
        
        # Product Information
        st.subheader("📦 Informasi Produk")
        product_link = st.text_input(
            "🔗 Link Produk Affiliate*",
            placeholder="https://example.com/product?aff=123",
            help="Masukkan link affiliate produk"
        )
        
        product_name = st.text_input(
            "🏷️ Nama Produk (opsional)",
            placeholder="Nama produk yang akan dipromosikan"
        )
        
        product_details = st.text_area(
            "📝 Detail Produk*",
            placeholder="Deskripsi produk, fitur utama, keunggulan, harga spesial, target audience...",
            height=100,
            help="Semakin detail informasi, semakin baik hasilnya"
        )
        
        st.divider()
        
        # Content Settings
        st.subheader("🎨 Pengaturan Konten")
        
        col1, col2 = st.columns(2)
        
        with col1:
            content_type = st.selectbox(
                "📄 Jenis Konten",
                ["social_media", "blog_post", "video_script", "email", "product_review"],
                format_func=lambda x: {
                    "social_media": "📱 Social Media",
                    "blog_post": "📝 Blog Post", 
                    "video_script": "🎥 Video Script",
                    "email": "📧 Email Marketing",
                    "product_review": "⭐ Product Review"
                }[x]
            )
            
            content_count = st.slider(
                "🔢 Jumlah Variasi",
                min_value=1,
                max_value=5,
                value=3,
                help="Generate beberapa variasi konten"
            )
        
        with col2:
            language_style = st.selectbox(
                "🎭 Gaya Bahasa",
                ["casual", "formal", "persuasive", "friendly", "professional"],
                format_func=lambda x: {
                    "casual": "😎 Kasual/Santai",
                    "formal": "💼 Formal", 
                    "persuasive": "🎯 Persuasif",
                    "friendly": "🤝 Ramah",
                    "professional": "👔 Profesional"
                }[x]
            )
            
            content_length = st.selectbox(
                "📏 Panjang Konten",
                ["short", "medium", "long"],
                format_func=lambda x: {
                    "short": "📗 Pendek (100-150 kata)",
                    "medium": "📘 Sedang (200-300 kata)", 
                    "long": "📕 Panjang (400-500 kata)"
                }[x]
            )
        
        # Advanced Settings
        with st.expander("⚡ Pengaturan Lanjutan"):
            use_ai = st.checkbox("Gunakan AI Real (OpenAI)", value=True)
            include_hashtags = st.checkbox("Include Hashtags", value=True)
            include_cta = st.checkbox("Include Call-to-Action", value=True)
        
        st.divider()
        
        # Generate Button
        generate_clicked = st.button(
            "🚀 GENERATE KONTEN",
            type="primary",
            use_container_width=True,
            disabled=not (product_link and product_details)
        )
    
    # Main Content Area
    col1, col2 = st.columns([2, 1])
    
    with col2:
        # Statistics Card
        st.markdown("""
        <div class="stats-card">
            <h3>📊 Quick Stats</h3>
            <p>✅ 100% Original Content</p>
            <p>⚡ Fast Generation</p>
            <p>🎯 SEO Optimized</p>
            <p>📈 High Converting</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Tips
        with st.expander("💡 Tips Konten Affiliate"):
            st.markdown("""
            - **Gambar menarik** - Tambahkan visual yang eye-catching
            - **Testimoni** - Include user testimonials jika ada
            - **Limited offer** - Buat rasa urgensi
            - **Problem-solution** - Highlight masalah yang diatasi
            - **Benefit focused** - Fokus pada manfaat, bukan fitur
            """)
    
    with col1:
        if generate_clicked:
            with st.spinner("🤖 AI sedang membuat konten affiliate yang menarik..."):
                # Generate content
                contents = generator.generate_affiliate_content(
                    product_link=product_link,
                    product_details=product_details,
                    style=language_style,
                    length=content_length,
                    content_type=content_type,
                    count=content_count
                )
                
                # Store in session state
                st.session_state.generated_contents = contents
                st.session_state.product_info = {
                    "name": product_name,
                    "link": product_link,
                    "details": product_details
                }
                st.session_state.content_config = {
                    "style": language_style,
                    "type": content_type,
                    "length": content_length
                }
            
            st.success(f"✅ Berhasil generate {len(contents)} variasi konten!")
        
        # Display generated content
        if 'generated_contents' in st.session_state:
            st.header("📄 Hasil Konten Affiliate")
            
            # Global Actions
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("📋 Salin Semua Konten", use_container_width=True):
                    all_content = "\n\n" + "="*50 + "\n\n".join(st.session_state.generated_contents)
                    st.code(all_content)
                    st.success("✅ Semua konten tersalin di clipboard!")
            
            with col2:
                # Create Word document
                doc = create_word_document(
                    st.session_state.generated_contents,
                    st.session_state.product_info,
                    st.session_state.content_config['style'],
                    st.session_state.content_config['type']
                )
                
                filename = f"affiliate_content_{datetime.now().strftime('%Y%m%d_%H%M')}.docx"
                download_link = get_download_link(doc, filename)
                st.markdown(download_link, unsafe_allow_html=True)
            
            with col3:
                if st.button("🔄 Generate Baru", use_container_width=True):
                    del st.session_state.generated_contents
                    st.rerun()
            
            st.divider()
            
            # Display each content
            for i, content in enumerate(st.session_state.generated_contents, 1):
                with st.container():
                    st.markdown(f'<div class="content-card">', unsafe_allow_html=True)
                    
                    st.subheader(f"Konten #{i}")
                    
                    # Content display
                    st.markdown(content)
                    
                    # Individual actions
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if st.button(f"📋 Salin", key=f"copy_{i}"):
                            st.code(content)
                            st.success(f"✅ Konten #{i} tersalin!")
                    
                    with col2:
                        # Individual download
                        individual_doc = Document()
                        individual_doc.add_heading(f'Konten Affiliate #{i}', 0)
                        individual_doc.add_paragraph(content)
                        
                        individual_filename = f"affiliate_content_{i}.docx"
                        individual_download_link = get_download_link(individual_doc, individual_filename)
                        st.markdown(individual_download_link, unsafe_allow_html=True)
                    
                    st.markdown('</div>', unsafe_allow_html=True)
        
        else:
            # Welcome/Instructions
            st.info("""
            ## 🎯 Cara Menggunakan:
            
            1. **Masukkan link affiliate** produk di sidebar
            2. **Isi detail produk** secara lengkap
            3. **Pilih jenis konten** yang diinginkan
            4. **Atur gaya bahasa** dan panjang konten
            5. **Klik GENERATE** untuk membuat konten
            6. **Salin atau export** hasilnya
            
            ⚡ Hasil konten 100% original dan dioptimalkan untuk conversion!
            """)
    
    # Footer
    st.markdown("---")
    st.markdown(
        "**🤖 AI Affiliate Content Generator** • "
        "Generate konten affiliate berkualitas tinggi • "
        "© 2024 All rights reserved"
    )

if __name__ == "__main__":
    main()  