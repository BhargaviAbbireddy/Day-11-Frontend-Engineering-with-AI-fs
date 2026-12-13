export type TicketFieldErrors = Partial<
  Record<"title" | "description" | "category" | "reporter_id", string>
>;

export function validateCreateTicketFields(fields: {
  title: string;
  description: string;
  category: string;
  reporterId: string;
}): TicketFieldErrors {
  const errors: TicketFieldErrors = {};
  if (fields.title.trim().length < 3) {
    errors.title = "Title must be at least 3 characters.";
  }
  if (fields.description.trim().length < 5) {
    errors.description = "Description must be at least 5 characters.";
  }
  if (fields.category.trim().length < 2) {
    errors.category = "Category must be at least 2 characters.";
  }
  if (!fields.reporterId) {
    errors.reporter_id = "Please select a reporter.";
  }
  return errors;
}
