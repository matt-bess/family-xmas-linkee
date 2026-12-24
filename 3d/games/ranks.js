/* ranks.js: what a number of XP makes you */
export const RANKS = [[0, "Sprout"], [150, "Elf"], [350, "Reindeer"], [600, "Snowman"], [850, "Santa"], [1000, "Pro"]], rankOf = x => RANKS.filter(r => x >= r[0]).pop()[1];
