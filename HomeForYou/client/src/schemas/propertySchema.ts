// What the API accepts, both to create a property and to edit one.
export interface PropertyWriteSchema {
  description: string;
  price: number;
  area: number;
  neighborhood_id: number;
}

export interface PropertySchema extends PropertyWriteSchema {
  id: number;
  user_id: number;
}

export interface PropertyPageSchema {
  items: PropertySchema[];
  total: number;
  // False when there are more matches than `total`, because counting stopped.
  total_is_exact: boolean;
  page: number;
  page_size: number;
}
