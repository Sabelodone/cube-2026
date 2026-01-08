import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "../../components/ui/card"
import { Button } from "../../components/ui/button"
import { FileText, Download, ExternalLink } from "lucide-react"

export default function ResourcesPage() {
  const guides = [
    { title: "Business Studies CAPS Grade 10-12", type: "PDF Guide", size: "2.4 MB" },
    { title: "Market Research Methodology", type: "Tutorial", size: "Online" },
    { title: "Brand Positioning Framework", type: "Template", size: "XLSX" },
    { title: "Department of Education Standards", type: "Official Doc", size: "1.1 MB" },
  ]

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div>
        <h1 className="text-2xl font-bold">Curriculum Resources</h1>
        <p className="text-muted-foreground">Supporting materials for CAPS Business Studies learners.</p>
      </div>

      <div className="grid gap-4">
        {guides.map((guide) => (
          <Card key={guide.title} className="hover:bg-accent/5 transition-colors">
            <CardContent className="p-4 flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className="size-10 rounded-lg bg-primary/10 flex items-center justify-center text-primary">
                  {guide.type === "Tutorial" ? <ExternalLink className="size-5" /> : <FileText className="size-5" />}
                </div>
                <div>
                  <p className="font-medium">{guide.title}</p>
                  <p className="text-sm text-muted-foreground">
                    {guide.type} • {guide.size}
                  </p>
                </div>
              </div>
              <Button variant="ghost" size="icon">
                <Download className="size-4" />
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card className="bg-primary text-primary-foreground border-none">
        <CardHeader>
          <CardTitle>Need help with your analysis?</CardTitle>
          <CardDescription className="text-primary-foreground/80">
            Join our weekly webinar on how to use AI to validate market segments for your school projects.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <Button variant="secondary">Register Now</Button>
        </CardContent>
      </Card>
    </div>
  )
}
