export interface Member {
  number: string;
  name: string;
  tier: string;
  sharesData: boolean | null;
}

export declare function currentMembers(): Member[];
