"use client";

import { ObjectListEditor, TextField } from "../kit";
import { FaqListEditor } from "./content";
import type { EditorProps, Faq } from "./types";

const labels = {
  headline: "Hero headline",
  intro: "Hero description",
  background: "Hero background (#RRGGBB)",
  image: "Hero image (HTTPS URL)",
  footer: "Footer description",
  email: "Contact email",
  phone: "Phone",
  location: "Location",
  about: "About us",
  mission: "Mission",
  vision: "Vision",
  values: "Values",
};
type Website = Record<keyof typeof labels, string> & {
  hidden: string[];
  tabs: { label: string; href: string }[];
  testimonials: { quote: string; author: string }[];
  faqs: Faq[];
};

function validHttps(value: string) {
  return /^https:\/\/[^/\\\s][^\\\s]*$/.test(value) && URL.canParse(value);
}

export function validateWebsite(value: Website): string | null {
  for (const field of Object.keys(labels) as (keyof typeof labels)[]) {
    if (field !== "background" && field !== "image" && !value[field]?.trim()) {
      return labels[field] + " is required.";
    }
  }
  if (value.background && !/^#[a-f0-9]{6}$/i.test(value.background)) return "Use a hex color such as #ccf2eb.";
  if (value.image && !validHttps(value.image)) return "Enter a valid HTTPS image URL.";
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(value.email)) return "Enter a valid contact email.";
  if (value.tabs.length > 5) return "Add up to five tabs.";
  for (const tab of value.tabs) {
    if (!tab.label.trim() || !(/^\/(?!\/)[^\\\s]*$/.test(tab.href) || validHttps(tab.href))) {
      return "Each tab needs a label and a local path or HTTPS URL.";
    }
  }
  if (value.testimonials.length > 30) return "Add up to 30 testimonials.";
  if (value.testimonials.some((item) => !item.quote.trim() || !item.author.trim())) {
    return "Enter a quote and attribution for each testimonial.";
  }
  if (value.faqs.length > 50) return "Add up to 50 questions.";
  if (value.faqs.some((item) => !item.q.trim() || !item.a.trim())) return "Complete each question and answer.";
  return null;
}

export function WebsiteEditor({ value, onChange, disabled }: EditorProps<Website>) {
  return (
    <fieldset disabled={disabled} className="space-y-5">
      {(Object.keys(labels) as (keyof typeof labels)[]).map((key) => (
        <TextField
          key={key}
          label={labels[key]}
          value={value[key]}
          maxLength={1000}
          onChange={(text) => onChange({ ...value, [key]: text ?? "" })}
        />
      ))}
      <h3>Visible sections</h3>
      <div className="flex flex-wrap gap-4">
        {["services", "benefits", "steps", "recruitment", "faq", "founders"].map((name) => (
          <label key={name}>
            <input
              type="checkbox"
              checked={!value.hidden.includes(name)}
              onChange={(e) =>
                onChange({
                  ...value,
                  hidden: e.target.checked ? value.hidden.filter((x) => x !== name) : [...value.hidden, name],
                })
              }
            />{" "}
            {name}
          </label>
        ))}
      </div>
      <h3>Additional navigation tabs</h3>
      <ObjectListEditor
        items={value.tabs}
        disabled={disabled}
        itemLabel="Tab"
        addLabel="Add tab"
        create={() => ({ label: "", href: "" })}
        onChange={(tabs) => onChange({ ...value, tabs })}
        render={(tab, update) => (
          <>
            <TextField label="Label" maxLength={30} value={tab.label} onChange={(v) => update({ label: v ?? "" })} />
            <TextField
              label="Path (/…) or HTTPS URL"
              maxLength={500}
              value={tab.href}
              onChange={(v) => update({ href: v ?? "" })}
            />
          </>
        )}
      />
      <h3>Testimonials</h3>
      <ObjectListEditor
        items={value.testimonials}
        disabled={disabled}
        itemLabel="Testimonial"
        addLabel="Add testimonial"
        create={() => ({ quote: "", author: "" })}
        onChange={(testimonials) => onChange({ ...value, testimonials })}
        render={(item, update) => (
          <>
            <TextField label="Quote" maxLength={1000} value={item.quote} onChange={(v) => update({ quote: v ?? "" })} />
            <TextField
              label="Attribution"
              maxLength={100}
              value={item.author}
              onChange={(v) => update({ author: v ?? "" })}
            />
          </>
        )}
      />
      <h3>Website FAQs (empty uses the original questions)</h3>
      <FaqListEditor faqs={value.faqs} disabled={disabled} onChange={(faqs) => onChange({ ...value, faqs })} />
    </fieldset>
  );
}
