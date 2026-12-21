export interface RatingEvent {
  season: number;
  code: string;
  name: string;
  type: string;
  url: string;
  record?: { wins: number; losses: number; ties: number };
}

export interface TeamRating {
  previousStage?: string | null;
  qualifiers?: QualifierResult[];
  score: number | null;
  reason: string;
  evidence: RatingEvent | null;
  rookieYear: number | null;
  seasons: number[];
  eventsWithRecords: number;
  bestQualificationRecord: RatingEvent | null;
}

export interface QualifierResult extends RatingEvent {
  date: string;
  rank: number | null;
  opr: number | null;
  awards: string[];
  alliance?: string;
  playoff?: string | null;
  field?: number;
  place?: string;
  points?: string;
  advanced?: boolean | null;
  slots?: number;
}
