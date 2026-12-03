// Maintained baseline roadmap. No client data or credentials.
export const applicationRegistry = [
  {
    "name": "Flooring CRM",
    "status": "Prototype",
    "version": "v2",
    "source": "Separate archive nexora-crm-local-v2.zip; not committed",
    "done": "Customer records, search, lead status, rectangular room measurements, follow-ups, CSV, SQLite",
    "tests": "8 automated tests reported passed; mobile visual verification pending",
    "next": "Preserve source archive, authentication, backup, analytics, browser tests",
    "market": "Contractors and service businesses"
  },
  {
    "name": "Project Measurement & Estimation Studio",
    "status": "Planned",
    "version": "Not started",
    "source": "Requirements in this registry",
    "done": "Requirements only: projects, floors, rooms, lobbies, corridors, irregular shapes, units, deductions, walls, ceilings, skirting, stairs, materials, labour, quotations, scaled plan import",
    "tests": "None",
    "next": "Build unit-aware calculation engine and multi-floor measurement schedule; verify formulas before UI",
    "market": "Flooring, construction, painting and interiors"
  },
  {
    "name": "Construction & Contractor Studio",
    "status": "Planned",
    "version": "Not started",
    "source": "Requirements in this registry",
    "done": "Concept only",
    "tests": "None",
    "next": "Validate market demand; reuse CRM and measurement engine",
    "market": "Contractors"
  },
  {
    "name": "Website Studio",
    "status": "Implemented",
    "version": "Core development branch",
    "source": "src/WebsiteStudio.tsx; engine/website.py",
    "done": "Static single and multi-page generation, design controls, preview and ZIP",
    "tests": "Prior CI browser and backend regression passed",
    "next": "Commercial client acceptance trials",
    "market": "Website development"
  },
  {
    "name": "AI Execution & Delivery",
    "status": "Implemented",
    "version": "Core development branch",
    "source": "src/ChatGPTExecution.tsx; src/DeliveryWorkspace.tsx",
    "done": "Guided manual ChatGPT workflow, source handoff, acceptance evidence, delivery ZIP",
    "tests": "CI 47141091179 passed",
    "next": "Commercial trials and gap-driven improvements",
    "market": "Cross-category freelance delivery"
  },
  {
    "name": "Excel & Financial Studio",
    "status": "Engine only",
    "version": "Core development branch",
    "source": "engine/inventory.py; engine/financial.py; engine/invoice.py",
    "done": "Workbook generation engines",
    "tests": "Inventory regression passed; full commercial acceptance pending",
    "next": "Verify financial and invoice workflows and dedicated UI",
    "market": "Business spreadsheets"
  },
  {
    "name": "Lead Intelligence",
    "status": "Existing separate app",
    "version": "Separate repository",
    "source": "https://github.com/MSHARIQSIDDIQUI/Nexora-new",
    "done": "Business discovery and lead management",
    "tests": "Not reverified in this change",
    "next": "Integrate when stable",
    "market": "Lead generation"
  },
  {
    "name": "Market Intelligence",
    "status": "Existing separate app",
    "version": "Separate repository",
    "source": "https://github.com/MSHARIQSIDDIQUI/Nexora-new",
    "done": "Separate trends workspace",
    "tests": "Not reverified in this change",
    "next": "Validate data coverage",
    "market": "Market research"
  },
  {
    "name": "Reusable Skills Library",
    "status": "Implemented",
    "version": "Core development branch",
    "source": "src/SkillManager.tsx; src/ProjectKnowledge.tsx",
    "done": "Manual skill and knowledge records",
    "tests": "Regression build passed; dedicated tests pending",
    "next": "Populate verified reusable capabilities",
    "market": "Internal productivity"
  },
  {
    "name": "Document Studio",
    "status": "Planned dedicated workspace",
    "version": "Not started as dedicated UI",
    "source": "Core roadmap",
    "done": "Some shared engines may exist",
    "tests": "Dedicated acceptance pending",
    "next": "Prioritize by genuine market benchmark",
    "market": "Freelance services"
  },
  {
    "name": "Automation Studio",
    "status": "Planned dedicated workspace",
    "version": "Not started as dedicated UI",
    "source": "Core roadmap",
    "done": "Some shared engines may exist",
    "tests": "Dedicated acceptance pending",
    "next": "Prioritize by genuine market benchmark",
    "market": "Freelance services"
  },
  {
    "name": "Creative Studio",
    "status": "Planned dedicated workspace",
    "version": "Not started as dedicated UI",
    "source": "Core roadmap",
    "done": "Some shared engines may exist",
    "tests": "Dedicated acceptance pending",
    "next": "Prioritize by genuine market benchmark",
    "market": "Freelance services"
  },
  {
    "name": "Accounting Studio",
    "status": "Planned dedicated workspace",
    "version": "Not started as dedicated UI",
    "source": "Core roadmap",
    "done": "Some shared engines may exist",
    "tests": "Dedicated acceptance pending",
    "next": "Prioritize by genuine market benchmark",
    "market": "Freelance services"
  },
  {
    "name": "Freelancer Studio",
    "status": "Planned dedicated workspace",
    "version": "Not started as dedicated UI",
    "source": "Core roadmap",
    "done": "Some shared engines may exist",
    "tests": "Dedicated acceptance pending",
    "next": "Prioritize by genuine market benchmark",
    "market": "Freelance services"
  }
];
