from flask import Blueprint, render_template, request, redirect, url_for, flash
from . import db
from .models import Job, Resume
from .utils import extract_text_from_file, match_resumes_to_job
import os

main = Blueprint("main", __name__)

@main.route("/")
def index():
    jobs = Job.query.order_by(Job.created_at.desc()).limit(6).all()
    return render_template("index.html", jobs=jobs)

@main.route("/jobs")
def jobs():
    jobs = Job.query.all()
    return render_template("jobs.html", jobs=jobs)

@main.route("/add_job", methods=["GET", "POST"])
def add_job():
    if request.method == "POST":
        job = Job(
            title=request.form["title"],
            company=request.form.get("company"),
            description=request.form["description"],
            requirements=request.form.get("requirements", " ")
        )
        db.session.add(job)
        db.session.commit()
        flash("Job posted successfully!")
        return redirect(url_for("main.jobs"))
    return render_template("add_job.html")

@main.route("/upload_resume", methods=["GET", "POST"])
def upload_resume():
    if request.method == "POST":
        if "resume" not in request.files:
            flash("No file part")
            return redirect(request.url)
        
        file = request.files["resume"]
        if file.filename == " ":
            flash("No selected file")
            return redirect(request.url)
        
        if file:
            content = extract_text_from_file(file)
            if len(content.strip()) < 10:
                flash("Could not extract meaningful text from file")
                return redirect(request.url)
            
            resume = Resume(filename=file.filename, content=content)
            db.session.add(resume)
            db.session.commit()
            flash("Resume uploaded successfully!")
            return redirect(url_for("main.matches"))
    return render_template("upload_resume.html")

@main.route("/matches")
def matches():
    job_id = request.args.get("job_id", type=int)
    if not job_id:
        jobs = Job.query.all()
        return render_template("matches.html", jobs=jobs, selected_job=None, matches=None)
    
    job = Job.query.get_or_404(job_id)
    resumes = Resume.query.all()
    match_scores = match_resumes_to_job(job.description + " " + (job.requirements or ""), resumes)
    
    ranked = []
    for rid, score in match_scores:
        res = next((r for r in resumes if r.id == rid), None)
        if res:
            ranked.append((res, score))
    
    return render_template("matches.html", jobs=[job], selected_job=job, matches=ranked)
