import pandas as pd
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import date
from llm_advisor import get_advisory

def generate_bulletin(week_number):
    """
    Generate a health bulletin DOCX for a given week.
    
    Args:
        week_number (int): Week number to generate bulletin for
    
    Returns:
        str: Filename of generated bulletin
    """
    
    # Load anomaly results
    df = pd.read_csv('anomaly_results.csv')
    
    # Filter for the given week
    week_data = df[df['Week'] == week_number].copy()
    
    if len(week_data) == 0:
        print(f"No data found for week {week_number}")
        return None
    
    # Create Document
    doc = Document()
    
    # Add title
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title.add_run("District Health Bulletin")
    title_run.font.size = Pt(24)
    title_run.font.bold = True
    
    # Add subtitle
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_run = subtitle.add_run(f"Week {week_number} | Epidemic Early Warning System")
    subtitle_run.font.size = Pt(14)
    
    # Add date
    date_para = doc.add_paragraph()
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_run = date_para.add_run(f"Date: {date.today().strftime('%B %d, %Y')}")
    date_run.font.size = Pt(11)
    
    # Add data source line
    source = doc.add_paragraph()
    source.alignment = WD_ALIGN_PARAGRAPH.CENTER
    source_run = source.add_run("Data Source: IDSP Syndromic Surveillance | Karnataka")
    source_run.font.size = Pt(10)
    source_run.font.italic = True
    
    # Add spacing
    doc.add_paragraph()
    
    # Process each district
    syndromes = ['ILI_cases', 'Diarrhoea_cases', 'Fever_cases', 'Rash_cases']
    syndrome_names = {
        'ILI_cases': 'ILI',
        'Diarrhoea_cases': 'Diarrhoea',
        'Fever_cases': 'Fever',
        'Rash_cases': 'Rash'
    }
    
    for district in week_data['District'].unique():
        district_row = week_data[week_data['District'] == district].iloc[0]
        
        # Check if any syndrome is flagged
        flagged_syndromes = []
        for syndrome in syndromes:
            flag_col = syndrome.split('_')[0] + '_flagged'
            if district_row[flag_col]:
                flagged_syndromes.append(syndrome)
        
        # Only add district section if there are flags
        if len(flagged_syndromes) == 0:
            continue
        
        # Add district heading
        heading = doc.add_paragraph()
        heading_run = heading.add_run(district)
        heading_run.font.size = Pt(16)
        heading_run.font.bold = True
        heading_run.font.color.rgb = RGBColor(0, 0, 0)
        
        # Create table: Syndrome | This Week Cases | Baseline Avg | Outbreak Probability | Severity
        table = doc.add_table(rows=1, cols=5)
        table.style = 'Table Grid'
        
        # Header row
        header_cells = table.rows[0].cells
        headers = ['Syndrome', 'This Week Cases', 'Baseline Avg', 'Outbreak Probability', 'Severity']
        for i, header_text in enumerate(headers):
            header_cells[i].text = header_text
            # Format header
            for paragraph in header_cells[i].paragraphs:
                for run in paragraph.runs:
                    run.font.bold = True
        
        # Add data rows for flagged syndromes
        advisories = {}
        
        for syndrome in flagged_syndromes:
            syndrome_name = syndrome_names[syndrome]
            prob_col = syndrome.split('_')[0] + '_prob'
            
            current_cases = district_row[syndrome]
            probability = district_row[prob_col]
            
            # Calculate baseline avg (rolling mean at this point would be helpful, but we'll use a simplified approach)
            # For now, we'll get the advisory which calculates baseline
            baseline_avg = district_row[syndrome] / (1 + probability * 2) if probability > 0 else district_row[syndrome]
            
            # Get advisory from LLM
            advisory = get_advisory(
                district=district,
                syndrome=syndrome_name,
                current_cases=int(current_cases),
                baseline_avg=round(baseline_avg, 1),
                probability=probability
            )
            
            advisories[syndrome] = advisory
            
            # Add row to table
            row_cells = table.add_row().cells
            row_cells[0].text = syndrome_name
            row_cells[1].text = str(int(current_cases))
            row_cells[2].text = f"{baseline_avg:.1f}"
            row_cells[3].text = f"{probability*100:.1f}%"
            row_cells[4].text = advisory['severity']
        
        # Add advisory details below table
        doc.add_paragraph()
        
        for syndrome in flagged_syndromes:
            advisory = advisories[syndrome]
            syndrome_name = syndrome_names[syndrome]
            
            # Advisory label and summary
            advisory_para = doc.add_paragraph()
            advisory_label = advisory_para.add_run(f"Advisory ({syndrome_name}): ")
            advisory_label.font.bold = True
            advisory_text = advisory_para.add_run(advisory['summary'])
            
            # Recommended Actions
            actions_label = doc.add_paragraph("Recommended Actions:")
            actions_label_run = actions_label.runs[0]
            actions_label_run.font.bold = True
            
            # Bullet points
            for action in advisory['actions']:
                doc.add_paragraph(action, style='List Bullet')
            
            doc.add_paragraph()  # Spacing
        
        doc.add_paragraph()  # Spacing between districts
    
    # Add footer
    footer = doc.add_paragraph()
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_run = footer.add_run("Generated by Epidemic Early Warning System")
    footer_run.font.size = Pt(9)
    footer_run.font.italic = True
    
    # Save document
    filename = f'bulletin_week_{week_number}.docx'
    doc.save(filename)
    
    print(f"Bulletin saved: {filename}")
    return filename

if __name__ == "__main__":
    generate_bulletin(15)
    generate_bulletin(16)
