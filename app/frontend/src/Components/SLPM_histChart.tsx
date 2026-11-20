import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Rectangle, LabelList } from "recharts"
import '../Styles/SLPM_histChart.css'

interface SLPMHistChartProps {
    title: string
    fighterA_name: string
    fighterB_name: string
    valueA: number | null
    valueB: number | null
}

const COLOR_A ="rgb(205, 82, 70)"
const COLOR_B = "rgb(47, 47, 189)"

function SLPMHistChart({ title, fighterA_name, fighterB_name, valueA, valueB } : SLPMHistChartProps) {
    if(valueA === null || valueB === null) {
        return <div className="ChartEmpty">Run a prediction to see {title}</div>
    }

    const data = [
        {fighter_name: fighterA_name, value: valueA, color: COLOR_A},
        {fighter_name: fighterB_name, value: valueB, color: COLOR_B}

    ]

    return (
        <div className="ChartContainer">
            <h2 className="ChartTitle">{title}</h2>
            <ResponsiveContainer width="100%" height="85%">
                <BarChart data={data} margin={{ top:20, right:20, bottom: 5, left: 0}}>
                    <XAxis dataKey="fighter_name" tick={{ fill: "#333"}} />
                    <YAxis tick={{ fill: "#333"}} />
                    <Tooltip formatter={(v) => Number(v).toFixed(2)} />
                    <Bar
                        dataKey="value"
                        radius={[6, 6, 0, 0]}
                        shape={(props) => <Rectangle {...props} fill={props.payload.color} />}
                    >
                        <LabelList dataKey="value" position="top" formatter={(v) => Number(v).toFixed(2)} />
                    </Bar>
                </BarChart>
            </ResponsiveContainer>
        </div>
    )
}
export default SLPMHistChart