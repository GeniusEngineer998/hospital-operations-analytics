// Hospital Operations Analytics — Power Query (M)
// In Power BI Desktop: Transform data > New Source > Blank Query,
// open Advanced Editor, paste this, then set FolderPath to the powerbi folder.
// Repeat per table by changing FileName, or use Get Data > Text/CSV per file.

let
    FolderPath = "C:\hospital-operations-analytics\powerbi\",
    FileName = "fact_surgeries.csv",
    Source = Csv.Document(
        File.Contents(FolderPath & FileName),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.None]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"date_key", Int64.Type}, {"planned_duration_min", Int64.Type},
        {"actual_duration_min", type number}, {"start_delay_min", type number},
        {"revenue_usd", type number}, {"cost_usd", type number},
        {"profit_usd", type number}, {"is_completed", Int64.Type},
        {"is_cancelled", Int64.Type}})
in
    Typed
