import { AlertTriangle } from 'lucide-react';

export function DisclaimerBlock() {
  return (
    <div className="bg-muted/40 rounded-xl p-6 border border-border/50">
      <div className="flex gap-4">
        <div className="flex-shrink-0">
          <div className="w-10 h-10 rounded-lg bg-muted flex items-center justify-center">
            <AlertTriangle className="w-5 h-5 text-muted-foreground" />
          </div>
        </div>
        <div className="flex-1 space-y-3 text-sm text-muted-foreground">
          <p>
            <span className="font-medium text-foreground">Important Note:</span>{' '}
            This model analyzes tax decisions for a single individual from age 72 to 82,
            starting with a $1,000,000 Traditional IRA balance.
          </p>
          <p>
            IRMAA (Income-Related Monthly Adjustment Amount) effects are not directly modeled.
            If annual income exceeds $106,000, individuals may pay approximately $300–$600
            per year in additional Medicare-related fees.
          </p>
          <p className="font-medium text-foreground">
            Each person's tax situation is unique and results are illustrative only.
            We recommend consulting a fee-only Certified Financial Planner (CFP) or tax
            advisor before making Roth conversion decisions.
          </p>
        </div>
      </div>
    </div>
  );
}