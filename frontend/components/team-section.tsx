"use client"

import { useState } from "react"
import { Users, Mail } from "lucide-react"

function LinkedinIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="currentColor">
      <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z" />
    </svg>
  )
}

function GithubIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z" />
    </svg>
  )
}

/* ─── Team Data ───────────────────────────────────────────────────────────── */
// Place member photos inside  /frontend/public/team/
// Filename must match the `photo` field below (e.g. menaka.jpg)
// Supported formats: .jpg  .jpeg  .png  .webp
const TEAM = [
  {
    name: "W.A.G. Menaka",
    title: "Full-Stack Developer &\nBreast Cancer AI Researcher",
    photo: "/team/menaka.jpg",
    initials: "GM",
    gradient: "from-blue-400 to-cyan-500",
    ring: "ring-blue-200",
    isLead: true,
    linkedin: "https://www.linkedin.com/in/gimhana-menake-586752282/",  // ← add your LinkedIn username
    github: "https://github.com/gimsonic/",          // ← add your GitHub username
    email: "menakaw-cs22017@stu.kln.ac.lk",             // ← add your email
  },
  {
    name: "J.V. Senanayake",
    title: "Lung Cancer AI Researcher",
    photo: "/team/senanayake.jpeg",
    initials: "JS",
    gradient: "from-blue-400 to-cyan-500",
    ring: "ring-blue-200",
    isLead: false,
    linkedin: "https://linkedin.com/in/",
    github: "https://github.com/",
    email: "senanayake@example.com",
  },
  {
    name: "D.T. Kularathne",
    title: "Skin Cancer AI Researcher",
    photo: "/team/kularathne.jpeg",
    initials: "DK",
    gradient: "from-blue-400 to-cyan-500",
    ring: "ring-blue-200",
    isLead: false,
    linkedin: "https://linkedin.com/in/",
    github: "https://github.com/",
    email: "kularathne@example.com",
  },
  {
    name: "G.S.M. Gallaba",
    title: "Oral Cancer AI Researcher",
    photo: "/team/gallaba.jpeg",
    initials: "GG",
    gradient: "from-blue-400 to-cyan-500",
    ring: "ring-blue-200",
    isLead: false,
    linkedin: "https://linkedin.com/in/",
    github: "https://github.com/",
    email: "gallaba@example.com",
  },
  {
    name: "H.C.P. Kanishka",
    title: "Oral Cancer AI Researcher",
    photo: "/team/kanishka.jpeg",
    initials: "HK",
    gradient: "from-blue-400 to-cyan-500",
    ring: "ring-blue-200",
    isLead: false,
    linkedin: "https://linkedin.com/in/",
    github: "https://github.com/",
    email: "kanishka@example.com",
  },
]

/* ─── Avatar Component ────────────────────────────────────────────────────── */
function Avatar({
  photo,
  initials,
  gradient,
  ring,
  name,
}: {
  photo: string
  initials: string
  gradient: string
  ring: string
  name: string
}) {
  const altPhoto = photo.endsWith(".jpg")
    ? photo.replace(/\.jpg$/, ".jpeg")
    : photo.replace(/\.jpeg$/, ".jpg")

  const [src, setSrc] = useState(photo)
  const [triedAlt, setTriedAlt] = useState(false)
  const [imgFailed, setImgFailed] = useState(false)

  const handleError = () => {
    if (!triedAlt) {
      setTriedAlt(true)
      setSrc(altPhoto)
    } else {
      setImgFailed(true)
    }
  }

  if (!imgFailed) {
    return (
      <img
        src={src}
        alt={name}
        onError={handleError}
        className={`h-24 w-24 rounded-full object-cover ring-4 ${ring} shadow-lg`}
      />
    )
  }

  return (
    <div
      className={`h-24 w-24 rounded-full bg-gradient-to-br ${gradient} ring-4 ${ring} shadow-lg flex items-center justify-center select-none`}
      aria-label={name}
    >
      <span className="text-2xl font-bold text-white tracking-wide">{initials}</span>
    </div>
  )
}

/* ─── Member Card ─────────────────────────────────────────────────────────── */
function MemberCard({ member }: { member: (typeof TEAM)[number] }) {
  return (
    <div
      className={`group relative flex flex-col items-center gap-3 rounded-2xl px-5 pb-6 pt-8 text-center transition-all duration-300 hover:-translate-y-1 ${member.isLead
        ? "border border-blue-200 bg-gradient-to-b from-blue-50/50 to-white shadow-md shadow-blue-900/5 hover:shadow-blue-900/10 md:col-span-2 lg:col-span-1"
        : "border border-slate-200 bg-white shadow-sm hover:shadow-lg"
        }`}
    >
      {/* Lead badge */}
      {member.isLead && (
        <span className="absolute -top-4 left-1/2 -translate-x-1/2 whitespace-nowrap inline-flex items-center gap-1.5 rounded-full border border-blue-200 bg-blue-50 px-3 py-1 text-[11px] font-semibold uppercase tracking-widest text-blue-600 shadow-sm">
          ★ Project Lead
        </span>
      )}

      {/* Soft glow on hover */}
      <div
        className={`pointer-events-none absolute inset-0 rounded-2xl bg-gradient-to-br ${member.gradient} opacity-0 group-hover:opacity-[0.04] transition-opacity duration-300`}
        aria-hidden="true"
      />

      {/* Avatar */}
      <Avatar
        photo={member.photo}
        initials={member.initials}
        gradient={member.gradient}
        ring={member.ring}
        name={member.name}
      />

      {/* Name & Title */}
      <div className="space-y-1">
        <h3 className="text-sm font-bold text-slate-900">{member.name}</h3>
        <p className="text-xs font-medium text-slate-400 leading-relaxed whitespace-pre-line min-h-[2.5rem] flex items-center justify-center">
          {member.title}
        </p>
      </div>

      {/* Social links */}
      <div className="relative z-10 mt-auto flex items-center justify-center gap-3 pt-1">
        <a
          href={member.linkedin}
          target="_blank"
          rel="noopener noreferrer"
          aria-label={`${member.name} LinkedIn`}
          className="text-slate-400 transition-colors hover:text-[#0A66C2]"
        >
          <LinkedinIcon className="h-4 w-4" />
        </a>
        <a
          href={member.github}
          target="_blank"
          rel="noopener noreferrer"
          aria-label={`${member.name} GitHub`}
          className="text-slate-400 transition-colors hover:text-slate-900"
        >
          <GithubIcon className="h-4 w-4" />
        </a>
        <a
          href={`mailto:${member.email}`}
          aria-label={`Email ${member.name}`}
          className="text-slate-400 transition-colors hover:text-blue-500"
        >
          <Mail className="h-4 w-4" />
        </a>
      </div>
    </div>
  )
}

/* ─── Section ─────────────────────────────────────────────────────────────── */
export function TeamSection() {
  return (
    <section id="team" className="relative overflow-hidden py-20 sm:py-28">
      {/* Subtle background decoration */}
      <div
        className="absolute inset-0 -z-10"
        style={{
          background:
            "radial-gradient(ellipse 80% 50% at 50% 0%, oklch(0.95 0.03 220 / 0.5), transparent)",
        }}
        aria-hidden="true"
      />

      <div className="mx-auto max-w-6xl px-4 sm:px-6">
        {/* Header */}
        <div className="mb-14 text-center">
          <span className="inline-flex items-center gap-2 rounded-full border border-border bg-secondary px-3 py-1 text-xs font-medium text-secondary-foreground mb-4">
            <Users className="size-3.5 text-primary" aria-hidden="true" />
            The Research Team
          </span>
          <h2 className="text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
            Meet the people behind{" "}
            <span
              style={{
                background: "linear-gradient(to right, #60a5fa, #22d3ee)",
                WebkitBackgroundClip: "text",
                WebkitTextFillColor: "transparent",
              }}
            >
              CurieSense AI
            </span>
          </h2>
        </div>

        {/* Cards Grid — all 5 in one row */}
        <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 xl:grid-cols-5">
          {TEAM.map((member) => (
            <MemberCard key={member.name} member={member} />
          ))}
        </div>

        {/* Bottom note */}
        <p className="mt-10 text-center text-xs text-slate-400">
          University of Kelaniya · Faculty of Computing and Technology · 2025 – 2026
        </p>
      </div>
    </section>
  )
}
