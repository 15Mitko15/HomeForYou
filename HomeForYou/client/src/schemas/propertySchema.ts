import z from "zod";

// What the API accepts, both to create a property and to edit one.
export const propertyWriteSchema = z.object({
  description: z.string(),
  price: z.number(),
  area: z.number(),
  neighborhood_id: z.number(),
});

export type PropertyWriteSchema = z.infer<typeof propertyWriteSchema>;

export const propertySchema = z.object({
  id: z.number(),
  description: z.string(),
  price: z.number(),
  area: z.number(),
  neighborhood_id: z.number(),
  user_id: z.number(),
});

export type PropertySchema = z.infer<typeof propertySchema>;

export const propertyPageSchema = z.object({
  items: z.array(propertySchema),
  total: z.number(),
  // False when there are more matches than `total`, because counting stopped.
  total_is_exact: z.boolean(),
  page: z.number(),
  page_size: z.number(),
});

export type PropertyPageSchema = z.infer<typeof propertyPageSchema>;
