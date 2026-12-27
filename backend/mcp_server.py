import os
import json
import re
from typing import Dict, List, Any, Optional
from pypdf import PdfReader

# API Key Configs
OPENAI_KEY = os.environ.get("OPENAI_API_KEY")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")

# Initialize OpenAI
openai_client = None
if OPENAI_KEY:
    try:
        from openai import OpenAI
        openai_client = OpenAI(api_key=OPENAI_KEY)
    except Exception as e:
        print(f"Error importing or initializing OpenAI client: {e}")

# Initialize Gemini fallback
gemini_configured = False
if GEMINI_KEY and not openai_client:
    try:
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_KEY)
        gemini_configured = True
    except Exception as e:
        print(f"Error importing or configuring Gemini: {e}")

# Standard sample job pool for recommendations
SAMPLE_JOBS = [
    {
        "id": "job_1",
        "title": "Senior Frontend Engineer (React)",
        "company": "TechStream Innovations",
        "location": "Remote (US/Canada)",
        "type": "Full-Time",
        "salary": "$120,000 - $145,000",
        "description": "We are seeking a React specialist to build interactive, premium web applications. Experience with state management (Redux/Zustand), CSS animations, and modern bundlers (Vite/Webpack) is essential.",
        "skills_required": ["React", "JavaScript", "CSS", "Vite", "TypeScript", "Redux", "Zustand"]
    },
    {
        "id": "job_2",
        "title": "Backend Developer (FastAPI & Python)",
        "company": "Helix Analytics",
        "location": "Hybrid (San Francisco, CA)",
        "type": "Full-Time",
        "salary": "$130,000 - $160,000",
        "description": "Join our platform team to build highly scalable RESTful services. You will design database schemas, optimize queries, and implement agentic pipelines using FastAPI, PostgreSQL, and LangGraph.",
        "skills_required": ["Python", "FastAPI", "PostgreSQL", "SQL", "LangGraph", "Docker", "REST API"]
    },
    {
        "id": "job_3",
        "title": "Full Stack Software Engineer",
        "company": "Nexus Web Solutions",
        "location": "Remote (Global)",
        "type": "Full-Time",
        "salary": "$100,000 - $130,000",
        "description": "Looking for a versatile full stack engineer to build both consumer-facing pages and robust server systems. Experience with Node.js/Python backend and React frontend is preferred.",
        "skills_required": ["React", "Node.js", "Python", "FastAPI", "JavaScript", "MongoDB", "SQL"]
    },
    {
        "id": "job_4",
        "title": "DevOps & Cloud Engineer",
        "company": "CloudForge",
        "location": "On-Site (Austin, TX)",
        "type": "Contract",
        "salary": "$80 - $105 / hour",
        "description": "Help migrate monolithic setups to serverless containerized architectures. Proficient in Docker, Kubernetes, AWS, and CI/CD automation pipelines.",
        "skills_required": ["Docker", "Kubernetes", "AWS", "CI/CD", "Linux", "Terraform", "Python"]
    }
]

# Course catalogs
COURSE_CATALOG = {
    "react": [
        {"title": "React JS Crash Course 2026", "platform": "YouTube", "provider": "Traversy Media", "link": "https://www.youtube.com/watch?v=w7ejDZ8SWv8"},
        {"title": "React - The Complete Guide (incl. Hooks, React Router, Redux)", "platform": "Udemy", "provider": "Maximilian Schwarzmüller", "link": "https://www.udemy.com/course/react-the-complete-guide-incl-redux/"}
    ],
    "fastapi": [
        {"title": "FastAPI Complete Tutorial - Web APIs with Python", "platform": "YouTube", "provider": "Tech With Tim", "link": "https://www.youtube.com/watch?v=tLKKmCO4DNE"},
        {"title": "Python FastAPI: Build a Modern Web API", "platform": "Udemy", "provider": "Jose Salvatierra", "link": "https://www.udemy.com/course/fastapi-with-python-and-postgresql/"}
    ],
    "python": [
        {"title": "Python for Beginners - Full Course", "platform": "YouTube", "provider": "Mosh Hamedani", "link": "https://www.youtube.com/watch?v=_uQrJ0TkZlc"},
        {"title": "100 Days of Code: The Complete Python Pro Bootcamp", "platform": "Udemy", "provider": "Dr. Angela Yu", "link": "https://www.udemy.com/course/100-days-of-code/"}
    ],
    "langgraph": [
        {"title": "LangGraph Tutorial: Build Agentic AI Workflows", "platform": "YouTube", "provider": "LangChain", "link": "https://www.youtube.com/watch?v=R8KGnS1_e0I"},
        {"title": "LangChain & LangGraph: Build AI Agents with Python", "platform": "Udemy", "provider": "Eden Marco", "link": "https://www.udemy.com/course/langchain-langgraph-build-ai-agents-with-python/"}
    ],
    "docker": [
        {"title": "Docker Tutorial for Beginners", "platform": "YouTube", "provider": "Programming with Mosh", "link": "https://www.youtube.com/watch?v=pTFZFxd4hOI"},
        {"title": "Docker and Kubernetes: The Complete Guide", "platform": "Udemy", "provider": "Stephen Grider", "link": "https://www.udemy.com/course/docker-and-kubernetes-the-complete-guide/"}
    ],
    "postgresql": [
        {"title": "PostgreSQL Tutorial for Beginners", "platform": "YouTube", "provider": "freeCodeCamp", "link": "https://www.youtube.com/watch?v=SpfIwlAYaKk"},
        {"title": "The Complete SQL Bootcamp: Go from Zero to Hero", "platform": "Udemy", "provider": "Jose Portilla", "link": "https://www.udemy.com/course/the-complete-sql-bootcamp/"}
    ],
    "aws": [
        {"title": "AWS Certified Cloud Practitioner Training Course", "platform": "YouTube", "provider": "freeCodeCamp", "link": "https://www.youtube.com/watch?v=3hLmDS179YE"},
        {"title": "Ultimate AWS Certified Cloud Practitioner", "platform": "Udemy", "provider": "Stephane Maarek", "link": "https://www.udemy.com/course/aws-certified-cloud-practitioner-new/"}
    ]
}

class MCPServer:
    def __init__(self):
        self.tools = {
            "parse_resume": self.parse_resume,
            "generate_qa": self.generate_qa,
            "evaluate_ats": self.evaluate_ats,
            "analyze_skill_gap": self.analyze_skill_gap,
            "recommend_jobs": self.recommend_jobs
        }

    def list_tools(self) -> List[Dict[str, Any]]:
        return [
            {"name": "parse_resume", "description": "Extracts raw text from PDF and TXT files."},
            {"name": "generate_qa", "description": "Formulates up to 10 resume doubts and extracts proof sentences."},
            {"name": "evaluate_ats", "description": "Calculates ATS scores and provides improvement insights."},
            {"name": "analyze_skill_gap", "description": "Finds missing skills and provides course links."},
            {"name": "recommend_jobs", "description": "Matches resume against sample jobs."}
        ]

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if tool_name not in self.tools:
            return {"error": f"Tool '{tool_name}' not found."}
        try:
            return self.tools[tool_name](**arguments)
        except Exception as e:
            return {"error": str(e)}

    # --- Tool 1: Parser ---
    def parse_resume(self, file_path: str) -> Dict[str, Any]:
        if not os.path.exists(file_path):
            return {"error": f"File not found at: {file_path}"}
        
        _, ext = os.path.splitext(file_path.lower())
        text_content = ""

        if ext == ".txt":
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text_content = f.read()
        elif ext == ".pdf":
            try:
                reader = PdfReader(file_path)
                pages_text = []
                for i in range(len(reader.pages)):
                    page_text = reader.pages[i].extract_text()
                    if page_text:
                        pages_text.append(page_text)
                text_content = "\n".join(pages_text)
            except Exception as e:
                return {"error": f"Failed parsing PDF: {str(e)}"}
        else:
            return {"error": "Unsupported file format. Please upload PDF or TXT."}

        text_content = re.sub(r'[ \t]+', ' ', text_content)
        return {"text": text_content, "length": len(text_content)}

    # --- Tool 2: QA Generation ---
    def generate_qa(self, resume_text: str, target_role: str) -> Dict[str, Any]:
        # 1. Try OpenAI
        if openai_client:
            try:
                prompt = f"""
                You are a technical interviewer for the role: "{target_role}".
                Ask up to 4 SHORT clarifying questions about the resume. Each question must be UNDER 10 WORDS.
                Example: "Do you know React hooks?" or "Years of Python experience?"

                Return JSON with key "questions", each item having:
                1. "id": "q_1", "q_2" etc.
                2. "question": Short question (max 10 words).
                3. "proof_context": Short line from resume that triggered this.
                4. "reason": One short sentence why you ask.

                Resume:
                ---
                {resume_text}
                ---
                """
                response = openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are a professional resume parser and senior developer. Return valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    timeout=8.0
                )
                data = json.loads(response.choices[0].message.content)
                if "questions" in data:
                    return {"questions": data["questions"][:10]}
            except Exception as e:
                print(f"OpenAI QA generation failed, trying fallback: {e}")

        # 2. Try Gemini
        if gemini_configured:
            try:
                model = genai.GenerativeModel("gemini-2.5-flash")
                prompt = f"""
                You are a technical interviewer for the role: "{target_role}".
                Ask up to 4 SHORT clarifying questions about the resume. Each question must be UNDER 10 WORDS.
                Example: "Do you know React hooks?" or "Years of Python experience?"

                Return JSON with key "questions", each item having "id", "question" (max 10 words), "proof_context" (short line from resume), "reason" (one sentence).
                Resume: {resume_text}
                """
                response = model.generate_content(prompt)
                response_text = response.text.strip()
                if response_text.startswith("```json"):
                    response_text = response_text[7:-3].strip()
                elif response_text.startswith("```"):
                    response_text = response_text[3:-3].strip()
                data = json.loads(response_text)
                if "questions" in data:
                    return {"questions": data["questions"][:10]}
            except Exception as e:
                print(f"Gemini QA generation failed, trying heuristics: {e}")

        # 3. Fallback to Local Heuristics
        lines = [line.strip() for line in resume_text.split('\n') if len(line.strip()) > 10]
        questions = []
        q_count = 1

        def find_exact_proof(keywords: List[str]) -> str:
            for line in lines:
                for kw in keywords:
                    if kw.lower() in line.lower():
                        return line
            return "General resume analysis."

        role_lower = target_role.lower()

        if "front" in role_lower or "react" in role_lower or "web" in role_lower:
            proof = find_exact_proof(["project", "experience", "work"]) or (lines[0] if lines else "Resume Header")
            questions.append({
                "id": f"q_{q_count}",
                "question": "Do you have React production experience?",
                "proof_context": proof,
                "reason": "Verifying frontend framework expertise."
            })
            q_count += 1

            proof_state = find_exact_proof(["react", "javascript", "frontend", "html"])
            questions.append({
                "id": f"q_{q_count}",
                "question": "Do you use Redux or Zustand for state?",
                "proof_context": proof_state,
                "reason": "Assessing state management knowledge."
            })
            q_count += 1

            proof_css = find_exact_proof(["css", "bootstrap", "tailwind", "design"])
            questions.append({
                "id": f"q_{q_count}",
                "question": "Do you use TailwindCSS or CSS Modules?",
                "proof_context": proof_css,
                "reason": "Validating styling skills."
            })
            q_count += 1
        else:
            # Backend or general fallback
            proof = find_exact_proof(["python", "backend", "developer", "engineer"])
            questions.append({
                "id": f"q_{q_count}",
                "question": "Have you built scalable REST APIs?",
                "proof_context": proof,
                "reason": "Evaluating backend architecture experience."
            })
            q_count += 1

            proof_db = find_exact_proof(["sql", "postgres", "mysql", "database", "query"])
            questions.append({
                "id": f"q_{q_count}",
                "question": "Have you optimized SQL queries before?",
                "proof_context": proof_db,
                "reason": "Investigating database depth."
            })
            q_count += 1

            proof_async = find_exact_proof(["api", "rest", "fastapi", "django", "flask"])
            questions.append({
                "id": f"q_{q_count}",
                "question": "Do you use async/await in Python?",
                "proof_context": proof_async,
                "reason": "Testing async programming knowledge."
            })
            q_count += 1

        return {"questions": questions}

    # --- Tool 3: ATS Agent ---
    def evaluate_ats(self, resume_text: str, target_role: str, qa_answers: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        # 1. Try OpenAI
        if openai_client:
            try:
                answers_context = ""
                if qa_answers:
                    answers_context = "User's clarifying answers to resume doubts:\n" + "\n".join(
                        [f"Q: {a.get('question')}\nA: {a.get('answer')}" for a in qa_answers]
                    )
                prompt = f"""
                Analyze the following candidate resume for the target role: "{target_role}".
                {answers_context}

                Evaluate:
                1. Match rate between resume keywords and target role.
                2. ATS readability score (0 to 100).
                3. High-impact improvements.
                4. Immediate changes needed.

                Return a JSON object with:
                - "score": number between 0 and 100
                - "improvements": array of strings
                - "changes": array of strings

                Resume text:
                {resume_text}
                """
                response = openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are a professional ATS scanner and career evaluator. Return valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    timeout=8.0
                )
                return json.loads(response.choices[0].message.content)
            except Exception as e:
                print(f"OpenAI ATS failed: {e}")

        # 2. Try Gemini
        if gemini_configured:
            try:
                model = genai.GenerativeModel("gemini-2.5-flash")
                answers_context = ""
                if qa_answers:
                    answers_context = "User's clarifying answers to resume doubts:\n" + "\n".join(
                        [f"Q: {a.get('question')}\nA: {a.get('answer')}" for a in qa_answers]
                    )
                prompt = f"""
                Analyze the following candidate resume for the target role: "{target_role}".
                {answers_context}

                Evaluate and return a JSON object with:
                - "score": number between 0 and 100
                - "improvements": array of strings
                - "changes": array of strings

                Resume text:
                {resume_text}
                """
                response = model.generate_content(prompt)
                response_text = response.text.strip()
                if response_text.startswith("```json"):
                    response_text = response_text[7:-3].strip()
                elif response_text.startswith("```"):
                    response_text = response_text[3:-3].strip()
                return json.loads(response_text)
            except Exception as e:
                print(f"Gemini ATS failed: {e}")

        # 3. Fallback to Local Heuristics
        score = 65
        resume_lower = resume_text.lower()
        role_lower = target_role.lower()

        keywords = {
            "frontend": ["react", "javascript", "css", "html", "vite", "typescript", "tailwind", "redux"],
            "backend": ["python", "fastapi", "postgresql", "sql", "docker", "api", "rest", "aws"]
        }

        matched_kws = []
        category = "frontend" if ("front" in role_lower or "react" in role_lower) else "backend"
        for kw in keywords[category]:
            if kw in resume_lower:
                score += 4
                matched_kws.append(kw.capitalize())

        if qa_answers:
            valid_answers = [a for a in qa_answers if len(a.get("answer", "").strip()) > 15]
            score += min(len(valid_answers) * 3, 12)

        score = min(max(score, 20), 98)

        return {
            "score": score,
            "improvements": [
                f"Strong inclusion of core technology keywords: {', '.join(matched_kws) if matched_kws else 'General development tools'}.",
                "Experience descriptions utilize action-oriented verbs.",
                "Resume layout is logically structured and parser-friendly."
            ],
            "changes": [
                f"Enhance the 'Summary' section to explicitly mention your target role as a '{target_role}' to improve matching.",
                "Quantify project achievements with specific metrics (e.g., 'improved load times by 30%', 'reduced API latency by 40%').",
                "Ensure standard headings are used so applicant tracking systems categorize sections correctly."
            ]
        }

    # --- Tool 4: Skill Gap ---
    def analyze_skill_gap(self, resume_text: str, target_role: str) -> Dict[str, Any]:
        # 1. Try OpenAI
        if openai_client:
            try:
                prompt = f"""
                Analyze the following candidate's resume for the target role: "{target_role}".
                Identify:
                1. Key skills they currently have.
                2. Key skills they are MISSING that are critical for a "{target_role}".
                3. Specific, highly popular YouTube and Udemy learning resources for the missing skills.

                Return a JSON object with:
                - "current_skills": array of strings
                - "missing_skills": array of strings
                - "recommendations": array of objects, each containing:
                  - "skill": name of skill (e.g. "React")
                  - "title": course title
                  - "platform": "YouTube" or "Udemy"
                  - "provider": instructor name
                  - "link": standard web URL

                Resume text:
                {resume_text}
                """
                response = openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are a specialized tech career consultant. Return valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    timeout=8.0
                )
                return json.loads(response.choices[0].message.content)
            except Exception as e:
                print(f"OpenAI Skill Gap failed: {e}")

        # 2. Try Gemini
        if gemini_configured:
            try:
                model = genai.GenerativeModel("gemini-2.5-flash")
                prompt = f"""
                Analyze this candidate's resume for the target role: "{target_role}".
                Identify current_skills, missing_skills, and learning recommendations.
                Return a JSON object with "current_skills", "missing_skills", and "recommendations" (with "skill", "title", "platform", "provider", "link").
                Resume text:
                {resume_text}
                """
                response = model.generate_content(prompt)
                response_text = response.text.strip()
                if response_text.startswith("```json"):
                    response_text = response_text[7:-3].strip()
                elif response_text.startswith("```"):
                    response_text = response_text[3:-3].strip()
                return json.loads(response_text)
            except Exception as e:
                print(f"Gemini Skill Gap failed: {e}")

        # 3. Fallback Heuristics
        resume_lower = resume_text.lower()
        role_lower = target_role.lower()

        all_skills = ["react", "fastapi", "python", "javascript", "typescript", "docker", "postgresql", "aws", "langgraph"]
        current_skills = []
        missing_skills = []

        for skill in all_skills:
            if skill in resume_lower:
                current_skills.append(skill.capitalize() if skill != "fastapi" else "FastAPI")
            else:
                is_relevant = False
                if "front" in role_lower or "react" in role_lower:
                    is_relevant = skill in ["react", "javascript", "typescript"]
                else:
                    is_relevant = skill in ["fastapi", "python", "postgresql", "docker", "langgraph", "aws"]

                if is_relevant:
                    missing_skills.append(skill.capitalize() if skill != "fastapi" else "FastAPI")

        if not missing_skills:
            missing_skills = ["Docker", "AWS", "LangGraph"]
        if not current_skills:
            current_skills = ["HTML/CSS", "JavaScript"]

        recommendations = []
        for missing in missing_skills:
            skill_key = missing.lower()
            if skill_key in COURSE_CATALOG:
                recommendations.extend(COURSE_CATALOG[skill_key])

        unique_recs = []
        seen_titles = set()
        for rec in recommendations:
            if rec["title"] not in seen_titles:
                seen_titles.add(rec["title"])
                rec_with_skill = rec.copy()
                rec_with_skill["skill"] = missing
                unique_recs.append(rec_with_skill)

        return {
            "current_skills": current_skills,
            "missing_skills": missing_skills,
            "recommendations": unique_recs[:6]
        }

    # --- Tool 5: Job Recommendations ---
    def recommend_jobs(self, resume_text: str, target_role: str, preferences: Optional[str] = None) -> Dict[str, Any]:
        # 1. Try OpenAI
        if openai_client:
            try:
                pref_text = f"User Preferences: {preferences}" if preferences else "No preferences specified."
                prompt = f"""
                Analyze the following candidate's resume for the target role: "{target_role}".
                {pref_text}

                Review the following available jobs:
                {json.dumps(SAMPLE_JOBS, indent=2)}

                For EACH job, calculate match percentage (0 to 100), and short strings for "why_fit" and "what_missing".
                Return a JSON object with a single key "recommendations" containing an array of objects. Each object must have:
                - "id": job's ID
                - "title": job title
                - "company": company name
                - "location": location
                - "salary": salary
                - "match_percentage": number between 0 and 100
                - "why_fit": string explaining why they fit
                - "what_missing": string explaining what they are missing

                Resume text:
                {resume_text}
                """
                response = openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are a professional placement director. Return valid JSON only."},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    timeout=8.0
                )
                return json.loads(response.choices[0].message.content)
            except Exception as e:
                print(f"OpenAI Job Rec failed: {e}")

        # 2. Try Gemini
        if gemini_configured:
            try:
                model = genai.GenerativeModel("gemini-2.5-flash")
                pref_text = f"User Preferences: {preferences}" if preferences else "No preferences specified."
                prompt = f"""
                Analyze the candidate's resume for the target role: "{target_role}".
                {pref_text}
                Evaluate against these jobs: {json.dumps(SAMPLE_JOBS, indent=2)}
                Return a JSON object with key "recommendations" containing lists with "id", "title", "company", "location", "salary", "match_percentage", "why_fit", "what_missing".
                Resume text:
                {resume_text}
                """
                response = model.generate_content(prompt)
                response_text = response.text.strip()
                if response_text.startswith("```json"):
                    response_text = response_text[7:-3].strip()
                elif response_text.startswith("```"):
                    response_text = response_text[3:-3].strip()
                return json.loads(response_text)
            except Exception as e:
                print(f"Gemini Job Rec failed: {e}")

        # 3. Fallback Heuristics
        resume_lower = resume_text.lower()
        pref_lower = preferences.lower() if preferences else ""
        recommendations = []

        for job in SAMPLE_JOBS:
            score = 60
            matched_skills = []
            missing_skills = []

            for skill in job["skills_required"]:
                if skill.lower() in resume_lower:
                    score += 6
                    matched_skills.append(skill)
                else:
                    score -= 3
                    missing_skills.append(skill)

            if "remote" in job["location"].lower() and "remote" in pref_lower:
                score += 10
            elif "hybrid" in job["location"].lower() and "hybrid" in pref_lower:
                score += 5

            score = min(max(score, 10), 98)

            why_fit = f"Possesses critical skills: {', '.join(matched_skills[:3])}." if matched_skills else "Aligns with developer stack."
            what_missing = f"Review standard technologies: {', '.join(missing_skills[:3])}." if missing_skills else "Excellent alignment."

            recommendations.append({
                "id": job["id"],
                "title": job["title"],
                "company": job["company"],
                "location": job["location"],
                "salary": job["salary"],
                "match_percentage": score,
                "why_fit": why_fit,
                "what_missing": what_missing
            })

        recommendations.sort(key=lambda x: x["match_percentage"], reverse=True)
        return {"recommendations": recommendations}
