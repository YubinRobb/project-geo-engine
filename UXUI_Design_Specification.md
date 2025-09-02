UX/UI Design Specification: Project GEO-Engine
Document Version: 1.0 (Foundation & Wireframes)

Date: September 1, 2025

Author: Limen AI Senior UXUI Expert

1.0 Overview & Guiding Principles
This document outlines the user experience and interface foundation for Project GEO-Engine, an AI-assisted content strategy and generation tool. The core vision is to create a human-centric workflow that amplifies the user's strategic expertise with the efficiency of generative AI.

All design decisions herein are guided by the following principles:

Human-in-the-Loop is Non-Negotiable: The user must have final control and approval over all content. The system is a tool to assist, not replace, human expertise.

Ease of Use is the Primary Goal: The paramount success metric for the MVP is creating a frictionless, intuitive, and self-explanatory user experience that requires minimal training.

Design for the Individual User: For the MVP, the entire workflow is optimized for a single user managing the process from start to finish.

2.0 Information Architecture (IA)
The application's structure is designed to be simple and task-oriented, comprising three primary views that map directly to the user's workflow.

IA Diagram:

[ 1. Projects Dashboard ] -> [ 2. Project Workspace ] -> [ 3. Article Editor View ]

Projects Dashboard: The application's entry point. Provides a high-level overview of all user projects and serves as the starting point for creating new projects.

Project Workspace (Content Matrix): The central hub for a single project. Users manage the entire content lifecycle here, from generating titles and drafts to tracking status and exporting the final package.

Article Editor View: The focused workspace for reviewing, directly editing, and using AI-assist features to refine a single article.

3.0 Core User Flow (The "Happy Path")
This flow describes the primary journey a user will take to achieve their goal:

Project Creation: The user lands on the Projects Dashboard, clicks "Create Project," and defines their core Content Pillars.

Content Generation: Inside the Project Workspace, the user generates article titles based on the pillars. The Content Matrix is populated.

Drafting: The user selects titles from the matrix and initiates the "Generate Drafts" batch process. Article statuses update to Pending Review.

Review & Refine (Core Loop): The user clicks an article to open the Article Editor View. They can:

Edit & Approve: Make direct text changes and approve the article.

AI-Assisted Rewrite: Provide feedback in a comment box and use the "Regenerate" function to get a revised draft from the AI.

Reject: Discard the draft if it's unsuitable.

Export: Once a sufficient number of articles are marked as Approved in the Project Workspace, the user exports the complete content package as a single downloadable file.

4.0 Low-Fidelity Wireframes & Rationale
The following wireframes serve as the architectural blueprint for the application's interface.

4.1 Wireframe: Projects Dashboard
Purpose: To provide an overview of all projects and serve as the main navigation hub.

Populated State:

+-----------------------------------------------------------------------------+
| [Project GEO-Engine]                                     [ User Profile O ] |
+-----------------------------------------------------------------------------+
|                                                                             |
|  Your Projects                                          [ + Create Project ]  |
|  -------------------------------------------------------------------------  |
|                                                                             |
|  +-----------------------------------------------------------------------+  |
|  | My Awesome Project                      Last updated: Today, 6:35 AM  |  |
|  | --------------------------------------------------------------------- |  |
|  | Progress: 85 / 150 Approved                                           |  |
|  | [▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░░░] 57%                         |  |
|  +-----------------------------------------------------------------------+  |
|                                                                             |
|  +-----------------------------------------------------------------------+  |
|  | Q4 Content Strategy - Blog            Last updated: August 28, 2025   |  |
|  | --------------------------------------------------------------------- |  |
|  | Progress: 120 / 120 Approved                                          |  |
|  | [▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓] 100%                        |  |
|  +-----------------------------------------------------------------------+  |
+-----------------------------------------------------------------------------+

Empty State:

+-----------------------------------------------------------------------------+
|                                                                             |
|  +-----------------------------------------------------------------------+  |
|  |                 Welcome to the GEO-Engine!                            |  |
|  |           You don't have any projects yet. Create your first          |  |
|  |           one to get started.                                         |  |
|  |                          [ + Create Project ]                           |  |
|  +-----------------------------------------------------------------------+  |
|                                                                             |
+-----------------------------------------------------------------------------+

Rationale:

Card-Based Layout: Organizes projects into scannable, distinct units.

Glanceable Progress: The progress bar and stats (85 / 150) allow users to assess project status instantly without navigating deeper, supporting the "Ease of Use" goal.

Clear CTA: The + Create Project button is prominent, guiding new and existing users to the primary starting action.

Helpful Empty State: The empty state is designed for onboarding, preventing new-user confusion and guiding them to their first successful action.

4.2 Wireframe: Project Workspace (Content Matrix)
Purpose: The central control panel for managing a project's content lifecycle.

+-----------------------------------------------------------------------------+
|  Projects > My Awesome Project                                              |
+-----------------------------------------------------------------------------+
|  Project Summary                                                            |
|  [ 150 TOTAL ARTICLES ]   [ 45 PENDING REVIEW ]   [ 85 APPROVED ]             |
+-----------------------------------------------------------------------------+
|  [Filter by Status ▼]   [Filter by Pillar ▼]      [ Search titles... ]      |
|                                                     [ Generate Drafts (12) ]  |
|                                                     [ Export Approved (85) ]  |
+-----------------------------------------------------------------------------+
|  [✓] | ARTICLE TITLE (Sort ^) |   STATUS   |     PILLAR     | LAST MODIFIED |
|-----------------------------------------------------------------------------|
|  [✓] | How does AI impact...  | Pending Review |  AI in SEO   |  Sep 1, 2025  |
|-----------------------------------------------------------------------------|
|  [ ] | What are the best...   |   Approved     | Brand Voice  |  Aug 30, 2025 |
+-----------------------------------------------------------------------------+

Rationale:

Summary Stats: Provides a high-level overview of the project's current state, allowing the user to understand their immediate workload.

Action-Oriented Controls: Filters and primary action buttons (Generate Drafts, Export) are grouped at the top for easy access and efficient workflow management.

Clear Data Table: The matrix displays all essential information for each article. The clickable title and clear status tags are the core interactive elements for managing the workflow.

4.3 Wireframe: Article Editor View
Purpose: A focused workspace for editing a single article and collaborating with the AI.

+-----------------------------------------------------------------------------+
| Projects > My Awesome Project > "How does AI impact..."                     |
+-----------------------------------------------------------------------------+
|                                               |                             |
|  ARTICLE EDITOR                               |  CONTROL PANEL              |
|  +--------------------------------------------+ | +-------------------------+ |
|  |  How does AI impact organic search...      | | | STATUS: Pending Review  | |
|  |  ----------------------------------------  | | | ----------------------- | |
|  |  [ B  I  U  H1 H2 •≡ ≡ ]                    | | | [    APPROVE ARTICLE    ] | |
|  |  +----------------------------------------+ | | | [       Reject        ] | |
|  |  |                                        | | | +-----------------------+ | |
|  |  |  <Article text appears here...>        | | | | Request a Revision    | | |
|  |  |                                        | | | +-----------------------+ | |
|  |  |                                        | | | | [Provide feedback...]   | | |
|  |  |                                        | | | | [ Regenerate with AI ]  | | |
|  |                                            | | +-----------------------+ | |
|  +--------------------------------------------+ | +-------------------------+ |
+-----------------------------------------------------------------------------+

Rationale:

Two-Column Layout: Separates the content (left) from the controls (right). This reduces cognitive load and allows the user to focus on editing while keeping all tools accessible.

Clear Action Hierarchy: The Approve Article button is the primary action, visually emphasized to guide the user toward the goal.

Dedicated AI-Assist Module: The Request a Revision module is a distinct, self-contained feature. This makes the novel AI interaction model intuitive and easy to understand.

5.0 Next Steps
This document completes the foundational UX and wireframing phase. The architecture and user flows are now defined and approved.

The next phase of the design process is Phase 3: High-Fidelity Mockups & Style Guide. This will involve:

Establishing a visual identity (color palette, typography, spacing).

Translating these wireframes into polished, pixel-perfect mockups.

Creating an interactive prototype to simulate the user flow for testing and stakeholder review.