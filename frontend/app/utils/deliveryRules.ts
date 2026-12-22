// Factual responsibility summary; original copy, not the ICC rule text.
export const deliveryRules = {
  EXW: {risk:'premises',cost:'delivery',export:'buyer',import:'buyer',insurance:'optional'},
  FCA: {risk:'carrierFca',cost:'delivery',export:'seller',import:'buyer',insurance:'optional'},
  CPT: {risk:'carrier',cost:'carriage',export:'seller',import:'buyer',insurance:'optional'},
  CIP: {risk:'carrier',cost:'carriage',export:'seller',import:'buyer',insurance:'clausesA'},
  DAP: {risk:'arrival',cost:'arrival',export:'seller',import:'buyer',insurance:'optional'},
  DPU: {risk:'unloaded',cost:'unloaded',export:'seller',import:'buyer',insurance:'optional'},
  DDP: {risk:'arrival',cost:'duties',export:'seller',import:'seller',insurance:'optional'},
  FAS: {risk:'alongside',cost:'delivery',export:'seller',import:'buyer',insurance:'optional'},
  FOB: {risk:'onboard',cost:'delivery',export:'seller',import:'buyer',insurance:'optional'},
  CFR: {risk:'onboard',cost:'carriage',export:'seller',import:'buyer',insurance:'optional'},
  CIF: {risk:'onboard',cost:'carriage',export:'seller',import:'buyer',insurance:'clausesC'},
} as const
export type DeliveryRule = keyof typeof deliveryRules
