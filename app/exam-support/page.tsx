import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../components/ui/card"
import { Button } from "../components/ui/button"
import { TutoringNav } from "../components/tutoring-nav"
import { Footer } from "../components/footer"
import { FileDown, GraduationCap, Clock, BookOpen } from "lucide-react"

export default function ExamSupportPage() {
  const pastPapers = [
    { subject: "Mathematics", years: ["2023", "2022", "2021"], color: "bg-blue-500/10 text-blue-600" },
    { subject: "Physical Science", years: ["2023", "2022", "2021"], color: "bg-emerald-500/10 text-emerald-600" },
    { subject: "Life Sciences", years: ["2023", "2022"], color: "bg-purple-500/10 text-purple-600" },
  ]

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <TutoringNav />
      <main className="flex-grow pt-24 pb-16">
        <div className="container px-4 mx-auto max-w-6xl">
          <div className="max-w-3xl mb-12">
            <h1 className="text-4xl md:text-5xl font-serif font-bold mb-4 tracking-tight leading-tight">
              NSC Exam Support Hub
            </h1>
            <p className="text-xl text-muted-foreground font-sans">
              Everything you need to master your Grade 12 finals. From past papers to examiner insights.
            </p>
          </div>

          <div className="grid gap-8 md:grid-cols-2 lg:grid-cols-3 mb-16">
            <Card className="border-none bg-muted/30 shadow-none hover:bg-muted/50 transition-colors">
              <CardHeader>
                <div className="size-12 rounded-xl bg-primary/10 flex items-center justify-center mb-2">
                  <BookOpen className="size-6 text-primary" />
                </div>
                <CardTitle>Revision Guides</CardTitle>
                <CardDescription>Comprehensive topic summaries aligned with the latest ATPs.</CardDescription>
              </CardHeader>
              <CardContent>
                <Button variant="outline" className="w-full bg-transparent">
                  Explore Guides
                </Button>
              </CardContent>
            </Card>

            <Card className="border-none bg-muted/30 shadow-none hover:bg-muted/50 transition-colors">
              <CardHeader>
                <div className="size-12 rounded-xl bg-primary/10 flex items-center justify-center mb-2">
                  <Clock className="size-6 text-primary" />
                </div>
                <CardTitle>Timed Mock Exams</CardTitle>
                <CardDescription>Simulated exam conditions to improve your time management.</CardDescription>
              </CardHeader>
              <CardContent>
                <Button variant="outline" className="w-full bg-transparent">
                  Start Practice
                </Button>
              </CardContent>
            </Card>

            <Card className="border-none bg-primary text-primary-foreground shadow-lg">
              <CardHeader>
                <div className="size-12 rounded-xl bg-white/20 flex items-center justify-center mb-2">
                  <GraduationCap className="size-6" />
                </div>
                <CardTitle>Examiner Insights</CardTitle>
                <CardDescription className="text-primary-foreground/80">
                  Tips from senior markers on common mistakes to avoid.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Button variant="secondary" className="w-full">
                  View Tips
                </Button>
              </CardContent>
            </Card>
          </div>

          <div className="space-y-6">
            <h2 className="text-2xl font-bold font-serif">Past Exam Papers</h2>
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              {pastPapers.map((paper) => (
                <Card key={paper.subject} className="border-border/50 shadow-sm overflow-hidden">
                  <div className={`h-1.5 w-full ${paper.color.split(" ")[0]}`} />
                  <CardHeader className="pb-3">
                    <CardTitle className="text-lg">{paper.subject}</CardTitle>
                    <CardDescription>Official NSC / IEB Papers</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    {paper.years.map((year) => (
                      <div
                        key={year}
                        className="flex items-center justify-between p-2 rounded-md bg-muted/20 hover:bg-muted/40 transition-colors group cursor-pointer"
                      >
                        <span className="text-sm font-medium">{year} Paper + Memo</span>
                        <FileDown className="size-4 text-muted-foreground group-hover:text-primary transition-colors" />
                      </div>
                    ))}
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>
        </div>
      </main>
      <Footer />
    </div>
  )
}
