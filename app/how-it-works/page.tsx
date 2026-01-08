import { TutoringNav } from "../components/tutoring-nav"
import { Video, Edit3, MessageSquare, PlayCircle, ShieldCheck } from "lucide-react"

export default function HowItWorksPage() {
  const steps = [
    {
      title: "Live Interactive Lessons",
      desc: "Join small groups (5–10 learners) in our digital classroom. Every session is live and interactive, not just a recording.",
      icon: Video,
      details: "Ask questions in real-time and get immediate answers.",
    },
    {
      title: "Digital Whiteboard",
      desc: "Watch as tutors break down complex problems on a live digital whiteboard, making difficult concepts visual and easy to follow.",
      icon: Edit3,
      details: "Step-by-step working for every calculation.",
    },
    {
      title: "Collaborative Problem Solving",
      desc: "Participate in group problem-solving exercises that build confidence and help you learn from your peers.",
      icon: MessageSquare,
      details: "Interactive polls and question segments.",
    },
    {
      title: "24/7 Session Replays",
      desc: "Every live lesson is automatically recorded and uploaded to your dashboard. Re-watch as many times as you need before exams.",
      icon: PlayCircle,
      details: "Organized by topic for quick revision.",
    },
  ]

  return (
    <div className="min-h-screen bg-white">
      <TutoringNav />

      <section className="py-20 bg-black text-white">
        <div className="container mx-auto px-4 max-w-4xl text-center">
          <h1 className="text-4xl md:text-5xl font-bold mb-6 italic">The Modern Way to Learn</h1>
          <p className="text-xl text-white/60 leading-relaxed italic">
            "Professional, structured, and designed for South African learners."
          </p>
        </div>
      </section>

      <section className="py-24">
        <div className="container mx-auto px-4 max-w-5xl">
          <div className="grid gap-16">
            {steps.map((step, idx) => (
              <div
                key={idx}
                className={`flex flex-col md:flex-row gap-12 items-center ${idx % 2 === 1 ? "md:flex-row-reverse" : ""}`}
              >
                <div className="flex-1 space-y-6">
                  <div className="w-12 h-12 rounded-full bg-primary/10 flex items-center justify-center text-primary font-bold">
                    {idx + 1}
                  </div>
                  <h2 className="text-3xl font-bold">{step.title}</h2>
                  <p className="text-lg text-black/70 leading-relaxed">{step.desc}</p>
                  <div className="p-4 rounded-xl border border-slate-100 bg-slate-50 flex items-center gap-3">
                    <ShieldCheck className="w-5 h-5 text-primary" />
                    <span className="text-sm font-medium italic">{step.details}</span>
                  </div>
                </div>
                <div className="flex-1 w-full aspect-video bg-slate-100 rounded-[2rem] border border-slate-200 flex items-center justify-center relative overflow-hidden group">
                  <step.icon className="w-16 h-16 text-primary/20 group-hover:scale-110 transition-transform duration-500" />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/5 to-transparent" />
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  )
}
