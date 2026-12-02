{{ config(materialized='table') }}

with final as (

    select
        wc.year,
        wc.exporter_iso3,
        wc.importer_iso3,
        wc.hs_code,
        wc.un_category_code,
        wc.volume_mt,
        wc.trade_value_usd,
        wc.confidence_tier,
        wc.mapping_confidence,
        wc.waste_fraction_scalar,
        wc.source_id,
        wc.data_source,
        wc.has_dual_source,
        wc.data_conflict,
        wc.exporter_basel_signatory,
        wc.exporter_ban_ratified,
        wc.importer_basel_signatory,
        wc.importer_ban_ratified,
        wc.importer_income_class,
        wc.basel_compliant,

        -- PRS risk flag: importer has PRS >= 7 (high or severe risk)
        coalesce(prs.prs_score >= 7, false) as prs_risk_flag,
        prs.prs_score as importer_prs_score,

        -- Adjusted volume accounting for waste fraction (for MEDIUM/LOW confidence codes)
        wc.volume_mt * wc.waste_fraction_scalar as estimated_ewaste_volume_mt,

        false as informal_estimate  -- reserved for future informal flow modeling

    from {{ ref('int_trade_flows_base') }} wc
    left join {{ ref('mart_processing_risk_scores') }} prs
        on wc.importer_iso3 = prs.country_iso3
        and wc.year = prs.year

)

select * from final
