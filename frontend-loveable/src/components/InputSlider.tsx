import React from 'react';
import { HelpCircle } from 'lucide-react';
import { Slider } from '@/components/ui/slider';
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip';

interface InputSliderProps {
  label: string;
  tooltip: string;
  value: number;
  onChange: (value: number) => void;
  min: number;
  max: number;
  step: number;
  prefix?: string;
  suffix?: string;
}

export function InputSlider({
  label,
  tooltip,
  value,
  onChange,
  min,
  max,
  step,
  prefix = '',
  suffix = '',
}: InputSliderProps) {
  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = parseFloat(e.target.value.replace(/[^0-9.]/g, ''));
    if (!isNaN(newValue)) {
      onChange(newValue);
    }
  };

  const handleInputBlur = () => {
    // Clamp value to min/max
    if (value < min) onChange(min);
    if (value > max) onChange(max);
  };

  const formatValue = (val: number) => {
    if (prefix === '$' && val >= 1000000) {
      return `$${(val / 1000000).toFixed(1)}M`;
    }
    if (prefix === '$' && val >= 1000) {
      return `$${(val / 1000).toFixed(0)}K`;
    }
    return `${prefix}${val.toLocaleString()}${suffix}`;
  };

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium">{label}</label>
          <Tooltip>
            <TooltipTrigger asChild>
              <button className="text-muted-foreground hover:text-foreground transition-colors">
                <HelpCircle className="w-4 h-4" />
              </button>
            </TooltipTrigger>
            <TooltipContent className="max-w-xs">
              <p className="text-xs">{tooltip}</p>
            </TooltipContent>
          </Tooltip>
        </div>
        <input
          type="text"
          value={formatValue(value)}
          onChange={handleInputChange}
          onBlur={handleInputBlur}
          className="w-24 text-right bg-muted/50 border border-input rounded-lg px-3 py-1.5 text-sm font-medium focus:outline-none focus:ring-2 focus:ring-ring/10 focus:border-primary/50"
        />
      </div>
      
      <Slider
        value={[value]}
        onValueChange={(values) => onChange(values[0])}
        min={min}
        max={max}
        step={step}
        className="w-full"
      />
      
      <div className="flex justify-between text-2xs text-muted-foreground">
        <span>{formatValue(min)}</span>
        <span>{formatValue(max)}</span>
      </div>
    </div>
  );
}