import { ScatterChart, Scatter, XAxis, YAxis, Tooltip, ResponsiveContainer, Rectangle, LabelList, Cell } from "recharts"
import '../Styles/Share_heatmap.css'




interface ShareHeatProps {
    title : string

    headShare : number | null
    bodyShare : number | null
    legShare : number | null
}


function ShareHeatMap({ title, headShare, bodyShare, legShare } : ShareHeatProps) {

    if (headShare == null || bodyShare == null || legShare == null) {
        return <div className="ChartEmpty">Run a prediction to see {title}</div>
    }

    const data = [
        {x:50, y: 95, value: headShare, bodyPart: 'Head'},
        {x:50, y: 69, value: bodyShare, bodyPart: 'Body'},
        {x:50, y: 20, value: legShare, bodyPart: 'Leg'}
    ]

    const Color = (share : number): string => {
        if (share > 0.70) return 'rgba(200, 0, 0, 0.7)'
        if (share > 0.20) return 'rgba(200, 93, 0, 0.7)'
        
        return 'rgb(200, 200, 0, 0.7)'
    }

    return (
        <div className="ChartContainer">
            <h2 className="ChartTitle">{title}</h2>
            <ResponsiveContainer width="100%" height="85%">
                {/* <img className="ShareImg" src='FOut.jpg'/> */}
                <ScatterChart className="ScatterC" margin={{ top:20, right:20, bottom: 5, left: 0}}>
                    
                    <defs>
                        <filter id="heat-blur">
                            <feGaussianBlur stdDeviation="5" />
                        </filter>
                    </defs>
                    
                    <XAxis type="number" dataKey="x" domain={[0, 100]} hide />
                    <YAxis type="number" dataKey="y" domain={[0, 100]} hide />
                    <Scatter 
                        data={data} 
                        shape = {(x: any) => (
                            <circle
                                cx = {x.cx}
                                cy = {x.cy}
                                r={55}
                                fill = {Color(x.payload.value)}
                                filter="url(#heat-blur)"
                            />
                            )   
                        }
                        >
                    </Scatter>
                </ScatterChart>
                
            </ResponsiveContainer>
        </div>
    )
}

export default ShareHeatMap
