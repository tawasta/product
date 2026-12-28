/** @odoo-module **/

import {FloatField, floatField} from "@web/views/fields/float/float_field";
import {registry} from "@web/core/registry";

/**
 * A float field stores an empty value as zero, which means that the
 * percentage has not been entered: it is shown empty, not as 0.00.
 */
export class RecyclabilityPercentageField extends FloatField {
    get formattedValue() {
        return this.value ? super.formattedValue : "";
    }
}

export const recyclabilityPercentageField = {
    ...floatField,
    component: RecyclabilityPercentageField,
};

registry
    .category("fields")
    .add("recyclability_percentage", recyclabilityPercentageField);
