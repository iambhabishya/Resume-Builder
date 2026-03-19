from openai import OpenAI
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def get_ai_response(prompt, max_tokens=500):
    """Get response from OpenAI API."""
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional resume writer and career coach. "
                        "You create ATS-friendly, impactful resume content."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=max_tokens,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"AI Error: {e}")
        return None


def generate_summary(name, job_title, experience, skills):
    """Generate professional summary."""
    prompt = f"""
    Write a professional resume summary (3-4 sentences) for:
    Name: {name}
    Target Role: {job_title}
    Experience: {experience}
    Key Skills: {skills}
    
    Make it professional, impactful, and ATS-friendly.
    Use strong action words. Only return the summary text.
    """
    return get_ai_response(prompt)


def enhance_skills(skills, job_title):
    """Suggest additional relevant skills."""
    prompt = f"""
    Current skills: {skills}
    Target job: {job_title}
    
    Return the original skills PLUS 5 additional relevant skills.
    Format: comma-separated list only. No explanations.
    """
    return get_ai_response(prompt, max_tokens=200)


def enhance_experience(experience, job_title):
    """Enhance work experience with action verbs."""
    prompt = f"""
    Rewrite this work experience for a {job_title} resume.
    Use strong action verbs, quantify achievements, make ATS-friendly.
    
    Original:
    {experience}
    
    Format each role as:
    **Company Name** | Role | Duration
    • Achievement/responsibility (use metrics where possible)
    
    Return ONLY the enhanced experience.
    """
    return get_ai_response(prompt, max_tokens=800)


def enhance_projects(projects, job_title):
    """Enhance project descriptions."""
    prompt = f"""
    Rewrite these project descriptions for a {job_title} resume.
    Make them concise, impactful, highlight technical skills and results.
    
    Original:
    {projects}
    
    Format:
    **Project Name** — Brief impactful description (Technologies: tech1, tech2)
    
    Return ONLY the enhanced descriptions.
    """
    return get_ai_response(prompt, max_tokens=600)


def generate_cover_letter(name, job_title, company, experience, skills):
    """Generate a cover letter."""
    prompt = f"""
    Write a professional cover letter for:
    Applicant: {name}
    Position: {job_title}
    Company: {company}
    Experience: {experience}
    Skills: {skills}
    
    Keep it concise (3-4 paragraphs), professional, and compelling.
    """
    return get_ai_response(prompt, max_tokens=800)


def get_resume_tips(job_title, experience):
    """Get AI tips to improve resume."""
    prompt = f"""
    Give 5 specific tips to improve a resume for a {job_title} position.
    Current experience: {experience}
    
    Format as numbered list. Be specific and actionable.
    """
    return get_ai_response(prompt, max_tokens=400)