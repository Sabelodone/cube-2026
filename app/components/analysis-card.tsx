import { Card, CardContent } from "../components/ui/card"
import { Badge } from "../components/ui/badge"
import { ExternalLink, Info } from "lucide-react"

interface AnalysisCardProps {
  brand: string
  link: string
  mention: string
  location: string
  score: number
  reasoning: string
}

export function AnalysisCard({ brand, link, mention, location, score, reasoning }: AnalysisCardProps) {
  return (
    <Card className="border shadow-sm hover:shadow-md transition-shadow">
      <CardContent className="p-6 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <h3 className="font-bold text-lg">{brand}</h3>
            <a
              href={link}
              target="_blank"
              rel="noopener noreferrer"
              className="text-muted-foreground hover:text-primary"
            >
              <ExternalLink className="w-4 h-4" />
            </a>
          </div>
          <div className="flex items-center gap-2">
            <span className="text-sm font-medium text-muted-foreground">Validity Score</span>
            <Badge variant={score >= 7 ? "default" : score >= 4 ? "secondary" : "destructive"} className="font-mono">
              {score}/10
            </Badge>
          </div>
        </div>

        <div className="space-y-2">
          <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-wider text-muted-foreground">
            <Info className="w-3 h-3" /> Location: {location}
          </div>
          <div className="p-3 bg-secondary/50 rounded-md border border-secondary italic text-sm relative">
            <span className="absolute -top-2 -left-1 text-2xl text-primary/20 font-serif">"</span>
            {mention}
            <span className="absolute -bottom-4 -right-1 text-2xl text-primary/20 font-serif">"</span>
          </div>
        </div>

        <div className="pt-2">
          <p className="text-sm leading-relaxed">
            <span className="font-bold">Reasoning:</span> {reasoning}
          </p>
        </div>
      </CardContent>
    </Card>
  )
}
