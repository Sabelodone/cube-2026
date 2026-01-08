import { TutoringNav } from "../components/tutoring-nav"
import { Footer } from "../components/footer"
import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card"
import { Badge } from "../components/ui/badge"
import { CheckCircle2, ChevronRight } from "lucide-react"

export default function CurriculumPage() {
  const terms = [
    {
      title: "Term 1",
      focus: "Foundation & Core Principles",
      topics: ["Algebraic Expressions", "Newton's Laws", "Chemical Bonding"],
    },
    {
      title: "Term 2",
      focus: "Application & Synthesis",
      topics: ["Differential Calculus", "Momentum & Impulse", "Evolution"],
    },
    { title: "Term 3", focus: "Advanced Concepts", topics: ["Optimization", "Electric Circuits", "Human Response"] },
    {
      title: "Term 4",
      focus: "Integration & Exam Readiness",
      topics: ["Mixed Problem Solving", "Past Paper Drill", "Data Handling"],
    },
  ]

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <TutoringNav />
      <main className="flex-grow pt-24 pb-16">
        <div className="container px-4 mx-auto max-w-4xl">
          <div className="text-center mb-16">
            <Badge className="mb-4 bg-primary/10 text-primary border-none">CAPS Aligned</Badge>
            <h1 className="text-4xl md:text-6xl font-serif font-bold mb-6 tracking-tight">The CAPS Mastery Map</h1>
            <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
              A transparent look at how we navigate the South African curriculum to ensure Grade 10-12 success.
            </p>
          </div>

          <div className="relative space-y-12 before:absolute before:inset-0 before:ml-5 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-border before:to-transparent">
            {terms.map((term, index) => (
              <div
                key={term.title}
                className="relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group"
              >
                <div className="flex items-center justify-center w-10 h-10 rounded-full border border-border bg-background shadow shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2">
                  <CheckCircle2 className={`size-5 ${index === 0 ? "text-primary" : "text-muted-foreground"}`} />
                </div>
                <Card className="w-[calc(100%-4rem)] md:w-[calc(50%-2.5rem)] p-1 bg-muted/20 border-none shadow-none group-hover:bg-muted/40 transition-all">
                  <CardHeader className="p-4">
                    <span className="text-xs font-mono font-bold text-primary uppercase tracking-widest">
                      {term.title}
                    </span>
                    <CardTitle className="text-xl mt-1">{term.focus}</CardTitle>
                  </CardHeader>
                  <CardContent className="p-4 pt-0">
                    <ul className="space-y-2">
                      {term.topics.map((topic) => (
                        <li key={topic} className="flex items-center gap-2 text-sm text-muted-foreground">
                          <ChevronRight className="size-3 text-primary" />
                          {topic}
                        </li>
                      ))}
                    </ul>
                  </CardContent>
                </Card>
              </div>
            ))}
          </div>
        </div>
      </main>
      <Footer />
    </div>
  )
}
