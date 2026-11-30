import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";

import PageVerification from "./PageVerification.vue";

const open = (props: Record<string, unknown> = {}) =>
  mount(PageVerification, { props: { verified: false, pending: 0, done: 1, total: 3, markable: 0, busy: false, ...props } });

describe("page vérifiée en entier", () => {
  it("ne se coche pas tant que des résultats attendent une décision", () => {
    const view = open({ pending: 2 });
    expect(view.find("input").element.disabled).toBe(true);
    expect(view.text()).toContain("2 résultat(s) à décider d'abord");
  });

  it("se coche, et se retire toujours", async () => {
    const view = open();
    await view.find("input").setValue(true);
    expect(view.emitted("toggle")).toEqual([[true]]);
    expect(open({ verified: true, pending: 2 }).find("input").element.disabled).toBe(false);
  });
});
