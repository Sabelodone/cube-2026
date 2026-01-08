import { TutoringNav } from "../components/tutoring-nav"
import { Badge } from "../components/ui/badge"
import { ShieldCheck, BookOpen, Calculator, Atom, Calendar } from "lucide-react"

export default function SubjectsPage() {
  const subjects = [
    {
      name: "Mathematics",
      icon: Calculator,
      grades: [10, 11, 12],
      topics: ["Algebra", "Functions", "Calculus", "Trigonometry", "Euclidean Geometry"],
      description: "From fundamentals to complex problem-solving, we cover the entire CAPS Maths syllabus.",
    },
    {
      name: "Physical Sciences",
      icon: Atom,
      grades: [10, 11, 12],
      topics: ["Mechanics", "Matter & Materials", "Chemical Change", "Electricity & Magnetism", "Waves, Sound & Light"],
      description: "Bridging the gap between theory and calculation in Physics and Chemistry.",
    },
  ]

  return (
    <div className="min-h-screen bg-white">
      <TutoringNav />

      <section className="py-20 bg-slate-50 border-b">
        <div className="container mx-auto px-4 max-w-4xl text-center">
          <Badge className="mb-4 bg-primary/10 text-primary border-none">Grade 10–12</Badge>
          <h1 className="text-4xl md:text-5xl font-bold mb-6">Subjects & Curriculum</h1>
          <p className="text-xl text-black/60 leading-relaxed italic">
            "Your child learns exactly what’s tested — nothing random."
          </p>
        </div>
      </section>

      <section className="py-24">
        <div className="container mx-auto px-4 max-w-6xl">
          <div className="grid md:grid-cols-2 gap-12">
            {subjects.map((subject, idx) => (
              <div key={idx} className="space-y-8">
                <div className="flex items-center gap-4">
                  <div className="w-14 h-14 rounded-2xl bg-black flex items-center justify-center">
                    <subject.icon className="w-7 h-7 text-primary" />
                  </div>
                  <div>
                    <h2 className="text-3xl font-bold">{subject.name}</h2>
                    <p className="text-black/60">CAPS Aligned • Grades {subject.grades.join(", ")}</p>
                  </div>
                </div>

                <p className="text-lg leading-relaxed text-black/70">{subject.description}</p>

                <div className="grid gap-4">
                  <h3 className="font-bold flex items-center gap-2">
                    <BookOpen className="w-4 h-4 text-primary" />
                    Key Topic Progression
                  </h3>
                  <div className="flex flex-wrap gap-2">
                    {subject.topics.map((topic) => (
                      <Badge key={topic} variant="outline" className="px-4 py-2 rounded-full font-medium">
                        {topic}
                      </Badge>
                    ))}
                  </div>
                </div>

                <div className="p-6 rounded-2xl border border-slate-100 bg-slate-50 space-y-4">
                  <h3 className="font-bold flex items-center gap-2">
                    <Calendar className="w-4 h-4 text-primary" />
                    Revision Timeline
                  </h3>
                  <div className="space-y-3">
                    <div className="flex justify-between items-center text-sm">
                      <span className="font-medium">Term 1: Core Fundamentals</span>
                      <span className="text-black/40">Feb - March</span>
                    </div>
                    <div className="flex justify-between items-center text-sm">
                      <span className="font-medium">Term 2: Mid-year Readiness</span>
                      <span className="text-black/40">May - June</span>
                    </div>
                    <div className="flex justify-between items-center text-sm">
                      <span className="font-medium">Term 3: Trial Exams Focus</span>
                      <span className="text-black/40">Aug - Sept</span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-24 p-12 rounded-[2rem] bg-black text-white text-center">
            <ShieldCheck className="w-12 h-12 text-primary mx-auto mb-6" />
            <h2 className="text-3xl font-bold mb-4 italic">Academic Reassurance</h2>
            <p className="text-xl text-white/60 max-w-2xl mx-auto mb-8 leading-relaxed">
              We track term plans and exam weightings for every grade, ensuring every hour of tutoring is spent on what
              matters for the final NSC exams.
            </p>
            <div className="h-1 w-24 bg-primary mx-auto" />
          </div>
        </div>
      </section>
    </div>
  )
}
