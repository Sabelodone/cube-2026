import { Card, CardContent, CardHeader, CardTitle } from "../components/ui/card"
import { CheckCircle2, AlertCircle, XCircle } from "lucide-react"
import { Button } from "../components/ui/button"

type ValidationStatus = "Validated" | "Partial" | "Invalid"

interface FinalAnalysisProps {
  status: ValidationStatus
  summary: string
  conclusion: string
}

export function FinalAnalysis({ status, summary, conclusion }: FinalAnalysisProps) {
  const config = {
    Validated: {
      icon: CheckCircle2,
      color: "text-emerald-600",
      bg: "bg-emerald-50",
      border: "border-emerald-200",
      label: "✅ Validated",
    },
    Partial: {
      icon: AlertCircle,
      color: "text-amber-600",
      bg: "bg-amber-50",
      border: "border-amber-200",
      label: "❓ Partially Validated",
    },
    Invalid: {
      icon: XCircle,
      color: "text-destructive",
      bg: "bg-red-50",
      border: "border-red-200",
      label: "❌ Not Validated",
    },
  }[status]

  const StatusIcon = config.icon

  return (
    <Card className={`border-2 ${config.border} shadow-lg overflow-hidden`}>
      <CardHeader className={`${config.bg} border-b ${config.border}`}>
        <div className="flex items-center gap-3">
          <StatusIcon className={`w-6 h-6 ${config.color}`} />
          <CardTitle className={`text-xl font-bold ${config.color}`}>{config.label}</CardTitle>
        </div>
      </CardHeader>
      <CardContent className="p-6 space-y-6">
        <div className="space-y-2">
          <h4 className="font-bold text-sm uppercase tracking-widest text-muted-foreground">Summary Analysis</h4>
          <p className="text-muted-foreground leading-relaxed italic">"{summary}"</p>
        </div>

        <div className="p-4 rounded-lg bg-secondary/30 border border-border">
          <p className="text-sm font-medium">{conclusion}</p>
        </div>

        <div className="pt-4 border-t space-y-4">
          <h4 className="font-bold text-sm uppercase tracking-widest text-muted-foreground">Awaiting Your Input:</h4>
          <div className="flex flex-wrap gap-3">
            <Button
              variant="outline"
              className="gap-2 border-emerald-200 text-emerald-700 hover:bg-emerald-50 bg-transparent"
            >
              <CheckCircle2 className="w-4 h-4" /> Approve
            </Button>
            <Button
              variant="outline"
              className="gap-2 border-amber-200 text-amber-700 hover:bg-amber-50 bg-transparent"
            >
              <AlertCircle className="w-4 h-4" /> Revise
            </Button>
            <Button
              variant="outline"
              className="gap-2 border-destructive/20 text-destructive hover:bg-destructive/5 bg-transparent"
            >
              <XCircle className="w-4 h-4" /> Reject
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
