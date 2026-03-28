from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class SocialLinks(BaseModel):
    linkedin: Optional[str] = None
    instagram: Optional[str] = None
    facebook: Optional[str] = None
    twitter: Optional[str] = None


class Testimonial(BaseModel):
    author: str
    text: str
    rating: Optional[int] = None


class Service(BaseModel):
    name: str
    description: str = ""


class TeamMember(BaseModel):
    name: str
    role: str = ""
    photo_url: Optional[str] = None


class FAQ(BaseModel):
    question: str
    answer: str


class Project(BaseModel):
    title: str
    description: str = ""
    image_url: Optional[str] = None
    year: Optional[int] = None
    location: Optional[str] = None


class NewsItem(BaseModel):
    title: str
    summary: str = ""
    date: Optional[str] = None
    image_url: Optional[str] = None


class ExtractedContent(BaseModel):
    company_id: int
    company_name: str
    tagline: Optional[str] = None
    description: str = ""
    services: list[Service] = []
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    logo_url: Optional[str] = None
    hero_image_url: Optional[str] = None
    gallery_image_urls: list[str] = []
    testimonials: list[Testimonial] = []
    team_members: list[TeamMember] = []
    faqs: list[FAQ] = []
    opening_hours: Optional[str] = None
    certifications: list[str] = []
    projects: list[Project] = []
    news_items: list[NewsItem] = []
    social_links: SocialLinks = SocialLinks()
    industry: Optional[str] = None
    founded_year: Optional[int] = None


class GeneratedSite(BaseModel):
    id: Optional[int] = None
    company_id: int
    template_used: str
    output_path: str
    vercel_url: Optional[str] = None
    vercel_deployment_id: Optional[str] = None
    generated_at: Optional[str] = None
