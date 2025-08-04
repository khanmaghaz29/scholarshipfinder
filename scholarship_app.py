import gradio as gr
import pandas as pd
import os

excel_path = 'Scholarship details (National + International) (1).xlsx'
if not os.path.exists(excel_path):
    raise FileNotFoundError(f"Excel file not found: {excel_path}")

dfs = pd.read_excel(excel_path, sheet_name=None)
sheet_names = list(dfs.keys())

def find_sheet(name):
    for s in sheet_names:
        if name.lower() in s.lower():
            return s
    return None

national_sheet = 'National Scholarships'
international_sheet = 'International Scholarships'
df_national = dfs.get(national_sheet)
df_international = dfs.get(international_sheet)
df_national_columns = df_national.columns.tolist() if df_national is not None else []
df_international_columns = df_international.columns.tolist() if df_international is not None else []

def render_scholarships(df, columns):
    with open("static/scholarship_styles.css") as f:
        css = f.read()
    html = f"""
    <link href='https://fonts.googleapis.com/css?family=Roboto:400,700' rel='stylesheet'>
    <style>{css}</style>
    """
    if df is None or not columns or df.empty:
        with open("static/error.html") as f:
            error_html = f.read().replace("{{sheets}}", ', '.join(sheet_names))
        html += error_html
        return html
    for _, row in df.iterrows():
        html += "<div class='card'>"
        html += "<div class='background'></div>"
        html += "<div style='flex:1; padding:32px 48px;'>"
        html += f"<div class='scholarship-title'>{row[columns[0]]}</div>"
        apply_link = None
        for col in columns[1:]:
            if 'link' in col.lower() or 'url' in col.lower() or 'apply' in col.lower():
                link = str(row[col]).strip()
                if link and link.startswith(('http://', 'https://')):
                    apply_link = link
            else:
                value = row[col] if pd.notnull(row[col]) else "<span style='color:#888;'>N/A</span>"
                html += f"<div class='scholarship-detail'><b>{col}:</b> {value}</div>"
        html += "</div>"
        if apply_link:
            html += f"<a href='{apply_link}' class='button-64' target='_blank' style='pointer-events:auto;'><span>Apply</span></a>"
        html += "</div>"
    return html

def get_province_column(df):
    for col in df.columns:
        if "province" in col.lower() or "region" in col.lower():
            return col
    return df.columns[0] if len(df.columns) > 0 else None

def make_category_filter(df):
    filter_choices = ["Merit Based", "Need Based", "Both"]
    return gr.Dropdown(choices=filter_choices, label="Filter by Category", elem_id="category-filter", interactive=True)

def filter_national_scholarships(category):
    if df_national is None or df_national.empty:
        return render_scholarships(df_national, df_national_columns)
    # Show all scholarships if no filter is selected
    if not category:
        filtered = df_national
    else:
        # User provided Excel row numbers, pandas iloc is zero-based and end is exclusive
        if category.lower() == "both":
            filtered = df_national.iloc[98:136]  # Excel 98-136 => iloc 97:137
        elif category.lower() == "merit based":
            filtered = df_national.iloc[144:153] # Excel 144-153 => iloc 143:154
        elif category.lower() == "need based":
            filtered = df_national.iloc[161:191] # Excel 161-191 => iloc 160:192
        else:
            filtered = df_national
    return render_scholarships(filtered, df_national_columns)

with gr.Blocks(theme=gr.themes.Soft(primary_hue="blue", secondary_hue="cyan")) as demo:
    with open("static/header.html") as f:
        header_html = f.read()
    gr.Markdown(header_html)
    with gr.Tab("International Scholarships"):
        gr.HTML(render_scholarships(df_international, df_international_columns))
    with gr.Tab("National Scholarships"):
        with gr.Row(elem_id="category-filter-row"):
            category_filter = make_category_filter(df_national)
            apply_btn = gr.Button("Apply", elem_id="filter-apply-btn")
        output_html = gr.HTML()
        def on_apply(category):
            return filter_national_scholarships(category)
        apply_btn.click(on_apply, inputs=category_filter, outputs=output_html)
        # Show all scholarships at start
        output_html.value = render_scholarships(df_national, df_national_columns)

demo.launch(pwa=True)
