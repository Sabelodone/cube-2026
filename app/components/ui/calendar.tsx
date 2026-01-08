"use client"

import * as React from "react"
import { ChevronLeft, ChevronRight } from "lucide-react"
import { cn } from "../lib/utils"
import { Button } from "./button"

export interface CalendarProps {
  className?: string
  mode?: "single"
  selected?: Date
  onSelect?: (date?: Date) => void
  disabled?: boolean
}

export function Calendar({
  className,
  selected,
  onSelect,
  disabled = false,
}: CalendarProps) {
  const [currentDate, setCurrentDate] = React.useState<Date>(
    selected ?? new Date()
  )

  // Sync external selected → internal state
  React.useEffect(() => {
    if (selected) {
      setCurrentDate(selected)
    }
  }, [selected])

  const daysInMonth = new Date(
    currentDate.getFullYear(),
    currentDate.getMonth() + 1,
    0
  ).getDate()

  const firstDayOfMonth = new Date(
    currentDate.getFullYear(),
    currentDate.getMonth(),
    1
  ).getDay()

  const monthNames = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
  ]

  const dayNames = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

  const prevMonth = () => {
    setCurrentDate(
      new Date(currentDate.getFullYear(), currentDate.getMonth() - 1, 1)
    )
  }

  const nextMonth = () => {
    setCurrentDate(
      new Date(currentDate.getFullYear(), currentDate.getMonth() + 1, 1)
    )
  }

  const handleDateClick = (day: number) => {
    const newDate = new Date(
      currentDate.getFullYear(),
      currentDate.getMonth(),
      day
    )
    setCurrentDate(newDate)
    onSelect?.(newDate)
  }

  const today = new Date()

  const isToday = (day: number) =>
    day === today.getDate() &&
    currentDate.getMonth() === today.getMonth() &&
    currentDate.getFullYear() === today.getFullYear()

  const isSelected = (day: number) =>
    selected &&
    day === selected.getDate() &&
    currentDate.getMonth() === selected.getMonth() &&
    currentDate.getFullYear() === selected.getFullYear()

  // Generate days array
  const days: (number | null)[] = []
  for (let i = 0; i < firstDayOfMonth; i++) {
    days.push(null)
  }
  for (let i = 1; i <= daysInMonth; i++) {
    days.push(i)
  }

  return (
    <div className={cn("p-4 border rounded-lg", className)}>
      <div className="flex items-center justify-between mb-4">
        <Button
          variant="ghost"
          size="icon"
          onClick={prevMonth}
          disabled={disabled}
          className="h-7 w-7"
        >
          <ChevronLeft className="h-4 w-4" />
        </Button>

        <div className="text-lg font-semibold">
          {monthNames[currentDate.getMonth()]} {currentDate.getFullYear()}
        </div>

        <Button
          variant="ghost"
          size="icon"
          onClick={nextMonth}
          disabled={disabled}
          className="h-7 w-7"
        >
          <ChevronRight className="h-4 w-4" />
        </Button>
      </div>

      <div className="grid grid-cols-7 gap-1 mb-2">
        {dayNames.map((day) => (
          <div
            key={day}
            className="text-center text-sm font-medium text-muted-foreground h-8 flex items-center justify-center"
          >
            {day}
          </div>
        ))}
      </div>

      <div className="grid grid-cols-7 gap-1">
        {days.map((day, index) => (
          <Button
            key={index}
            variant="ghost"
            size="icon"
            className={cn(
              "h-9 w-9 p-0 text-sm font-normal",
              day && isToday(day) && "bg-accent text-accent-foreground",
              day && isSelected(day) &&
                "bg-primary text-primary-foreground hover:bg-primary"
            )}
            onClick={() => day && !disabled && handleDateClick(day)}
            disabled={!day || disabled}
          >
            {day ?? ""}
          </Button>
        ))}
      </div>
    </div>
  )
}
